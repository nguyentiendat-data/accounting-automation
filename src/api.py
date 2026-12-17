"""Local FastAPI service. File ingestion is a staging demo, not real ERP posting."""
import io, os, sqlite3
from pathlib import Path
from fastapi import FastAPI, UploadFile, File, Header, HTTPException
from pydantic import BaseModel
import pandas as pd
from dotenv import load_dotenv
from src.etl import connect, init, ingest, DB
from src.validation import SCHEMAS
from src.reconciliation import export_reports
from ai.invoice_extraction import extract_invoice
from ai.rag_assistant import answer
load_dotenv()
app=FastAPI(title='Accounting Automation Sandbox')

def authorize(x_api_key):
    import hmac
    key=os.getenv('INGEST_API_KEY')
    if key and not hmac.compare_digest(key,x_api_key or ''): raise HTTPException(401,'Invalid API key')

def get_db():
    c=connect(os.getenv('ACCOUNTING_DB',str(DB)))
    # Initialize fresh local sandbox only. Existing schema managed by ETL.
    if not c.execute("SELECT 1 FROM sqlite_master WHERE type='view' AND name='monthly_finance'").fetchone(): init(c)
    return c

@app.get('/health')
def health(): return {'status':'ok','mode':'sandbox'}

class Batch(BaseModel):
    rows:list[dict]
    batch_id:str|None=None

@app.post('/ingest/{kind}')
def ingest_json(kind:str,body:Batch,x_api_key:str|None=Header(default=None)):
    authorize(x_api_key)
    if kind not in SCHEMAS or not body.rows or len(body.rows)>20000: raise HTTPException(400,'Invalid dataset or row count')
    c=get_db()
    try: return ingest(c,pd.DataFrame(body.rows),kind,body.batch_id)
    except ValueError as e: raise HTTPException(422,str(e)) from e
    finally: c.close()

@app.post('/ingest-file/{kind}')
async def ingest_file(kind:str,file:UploadFile=File(...),x_api_key:str|None=Header(default=None)):
    authorize(x_api_key)
    if kind not in SCHEMAS: raise HTTPException(400,'Unknown dataset')
    content=await file.read(10_000_001)
    if len(content)>10_000_000: raise HTTPException(413,'Max 10 MB')
    suffix=Path(file.filename or '').suffix.lower()
    try:
        if suffix=='.xlsx': frame=pd.read_excel(io.BytesIO(content),dtype=object)
        elif suffix=='.csv': frame=pd.read_csv(io.BytesIO(content),dtype=object,keep_default_na=False)
        else: raise ValueError('Only CSV and XLSX')
        if len(frame)>20000 or frame.empty: raise ValueError('Invalid row count')
        c=get_db()
        try: return ingest(c,frame,kind)
        finally: c.close()
    except (ValueError,TypeError,UnicodeError) as e: raise HTTPException(422,str(e)) from e

@app.post('/reports/refresh')
def refresh(x_api_key:str|None=Header(default=None)):
    authorize(x_api_key); c=get_db()
    try: return export_reports(c,Path(os.getenv('ACCOUNTING_DB',str(DB))).parent)
    finally: c.close()

@app.post('/ai/extract-invoice')
async def extraction(file:UploadFile=File(...),x_api_key:str|None=Header(default=None)):
    authorize(x_api_key); content=await file.read(5_000_001)
    if len(content)>5_000_000: raise HTTPException(413,'Max 5 MB')
    try: return extract_invoice(content)
    except ValueError as e: raise HTTPException(422,str(e)) from e

class Question(BaseModel): question:str
@app.post('/ai/ask')
def ask(body:Question,x_api_key:str|None=Header(default=None)):
    authorize(x_api_key); return answer(body.question)
