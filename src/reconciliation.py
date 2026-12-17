"""Reports and exact bank-vs-ERP checks, plus invoice settlement status."""
from pathlib import Path
import json
import pandas as pd

def export_reports(con,out):
    out=Path(out); out.mkdir(parents=True,exist_ok=True)
    reports={name:pd.read_sql_query(f'SELECT * FROM {name} ORDER BY {order}',con) for name,order in [('monthly_finance','month'),('bank_reconciliation','transaction_id'),('document_reconciliation','document_id'),('unallocated_bank','transaction_id')]}
    for name,df in reports.items(): df.to_csv(out/f'{name}.csv',index=False)
    m=reports['monthly_finance']; b=reports['bank_reconciliation']; d=reports['document_reconciliation']
    counts={k:int(v) for k,v in b.status.value_counts().items()}; bank_count=int(b.bank_vnd.notna().sum()); matched=counts.get('matched',0)
    summary={ 'revenue_vnd':int(m.revenue_vnd.sum()),'expense_vnd':int(m.expense_vnd.sum()),'operating_result_vnd':int(m.operating_result_vnd.sum()),'net_cash_vnd':int(m.net_cash_vnd.sum()),'bank_transactions':bank_count,'bank_match_count':matched,'bank_match_rate':matched/bank_count if bank_count else None,'bank_status':counts,'document_status':{k:int(v) for k,v in d.status.value_counts().items()},'unallocated_bank':len(reports['unallocated_bank']),'receivables_vnd':int(d.loc[d.direction.eq('IN'),'outstanding_vnd'].clip(lower=0).sum()),'payables_vnd':int(d.loc[d.direction.eq('OUT'),'outstanding_vnd'].clip(lower=0).sum())}
    (out/'summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8'); return summary
