"""Batch ETL and idempotent incremental ingestion. Run from project root."""
from pathlib import Path
import sqlite3, hashlib, json
from datetime import datetime, timezone
import pandas as pd
from src.validation import validate, SCHEMAS
ROOT=Path(__file__).resolve().parents[1]
DB=ROOT/'data/processed/accounting.sqlite'

def connect(path=DB):
    path=Path(path); path.parent.mkdir(parents=True,exist_ok=True)
    con=sqlite3.connect(path,timeout=30)
    con.execute('PRAGMA foreign_keys=ON'); con.execute('PRAGMA busy_timeout=30000')
    return con

def init(con):
    for file in ['schema.sql','reconciliation.sql','analytics.sql']:
        con.executescript((ROOT/'sql'/file).read_text())

def read_file(path):
    path=Path(path)
    if path.suffix.lower()=='.xlsx': return pd.read_excel(path,dtype=object)
    if path.suffix.lower()=='.csv': return pd.read_csv(path,dtype=object,keep_default_na=False)
    raise ValueError('Only CSV and XLSX are supported')

def ingest(con, frame, kind, batch_id=None):
    if kind not in SCHEMAS: raise ValueError('Unknown dataset')
    valid,issues=validate(frame,kind)
    digest=hashlib.sha256(frame.to_csv(index=False).encode()).hexdigest()
    batch_id=batch_id or f'{kind}:{digest}'
    key=SCHEMAS[kind][0]; cols=list(valid.columns); accepted=0; repeated=0
    with con:
        con.execute('BEGIN IMMEDIATE')
        prior=con.execute('SELECT payload_hash,source,accepted,rejected,repeated FROM ingest_audit WHERE batch_id=?',(batch_id,)).fetchone()
        if prior:
            if prior[:2]!=(digest,kind): raise ValueError('Batch ID already used for different payload')
            return dict(batch_id=batch_id,accepted=prior[2],rejected=prior[3],repeated=prior[4],replayed=True,issues=[])
        for row in valid.itertuples(index=False,name=None):
            old=con.execute(f'SELECT {",".join(cols)} FROM {kind} WHERE {key}=?',(row[0],)).fetchone()
            if old is None:
                con.execute(f'INSERT INTO {kind} ({",".join(cols)}) VALUES ({",".join("?" for _ in cols)})',row); accepted+=1
            elif tuple(old)==tuple(row): repeated+=1
            else:
                issues.loc[len(issues)]=[kind,0,row[0],'existing_key_conflict']
        con.execute('INSERT INTO ingest_audit VALUES (?,?,?,?,?,?,?)',(batch_id,kind,digest,accepted,len(issues),repeated,datetime.now(timezone.utc).isoformat()))
    return dict(batch_id=batch_id,accepted=accepted,rejected=len(issues),repeated=repeated,replayed=False,issues=issues.to_dict('records'))

def run(raw=ROOT/'data/raw', out=ROOT/'data/processed', reset=False):
    raw=Path(raw); out=Path(out); out.mkdir(parents=True,exist_ok=True); path=out/'accounting.sqlite'
    if reset and path.exists(): path.unlink()
    con=connect(path); init(con); results=[]
    try:
        for kind in SCHEMAS:
            results.append(ingest(con,read_file(raw/f'{kind}.csv'),kind))
        from src.reconciliation import export_reports
        summary=export_reports(con,out)
        (out/'etl_run.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
        pd.DataFrame([i for r in results for i in r['issues']],columns=['source','row','record_id','reason']).to_csv(out/'data_quality_issues.csv',index=False)
        return summary
    finally: con.close()

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser(); p.add_argument('--reset',action='store_true'); a=p.parse_args()
    print(json.dumps(run(reset=a.reset),indent=2))
