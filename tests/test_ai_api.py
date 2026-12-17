from ai.invoice_extraction import extract_text,validate_fields,extract_invoice
from ai.rag_assistant import answer
from fastapi.testclient import TestClient
from src.api import app
from pathlib import Path

def test_invoice_validation():
    fields=extract_text('Invoice ID: A1\nInvoice Date: 2026-01-01\nSubtotal VND: 100\nTax VND: 10\nTotal VND: 111');assert validate_fields(fields)[1]==['total_mismatch']

def test_pdf():
    p=Path(__file__).resolve().parents[1]/'data/raw/demo_invoice.pdf';r=extract_invoice(p.read_bytes());assert r['fields']['total_vnd']==1100000 and r['validation_errors']==[] and r['review_required']

def test_retrieval():
    assert answer('How to handle partial settlement and outstanding receivables?')['sources'];assert answer('quantum zebras astrophysics')['sources']==[]

def test_api(monkeypatch,tmp_path):
    monkeypatch.setenv('ACCOUNTING_DB',str(tmp_path/'sandbox.sqlite'));monkeypatch.setenv('INGEST_API_KEY','test');client=TestClient(app);assert client.get('/health').status_code==200
    row=dict(invoice_id='I1',invoice_date='2026-01-01',due_date='2026-01-15',customer_id='C',category='Home',amount_vnd=100)
    assert client.post('/ingest/invoices',json={'rows':[row]}).status_code==401
    h={'X-API-Key':'test'};r=client.post('/ingest/invoices',json={'rows':[row]},headers=h);assert r.status_code==200 and r.json()['accepted']==1
    r=client.post('/reports/refresh',headers=h);assert r.json()['revenue_vnd']==100

def test_xlsx_api(monkeypatch,tmp_path):
    monkeypatch.setenv('ACCOUNTING_DB',str(tmp_path/'sandbox.sqlite'));monkeypatch.delenv('INGEST_API_KEY',raising=False);client=TestClient(app)
    p=Path(__file__).resolve().parents[1]/'data/raw/email_invoice_batch.xlsx'
    r=client.post('/ingest-file/invoices',files={'file':(p.name,p.read_bytes(),'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')});assert r.status_code==200 and r.json()['accepted']==5
