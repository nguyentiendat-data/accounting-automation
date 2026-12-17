import pandas as pd
from src.etl import connect,init,ingest,run
from data.generate_data import generate

def test_reconciliation_cases(tmp_path):
    c=connect(tmp_path/'demo.sqlite');init(c)
    docs=[dict(invoice_id=f'I{i}',invoice_date='2026-01-01',due_date='2026-01-15',customer_id='C',category='Home',amount_vnd=100) for i in range(1,5)]
    bank=[('B1','I1','IN',60),('B2','I1','IN',40),('B3','I2','IN',50),('B4','I3','IN',110),('B5','I4','OUT',100),('B6','','IN',90)]
    ledger=[('L1','B1','IN',60),('L2','B2','IN',39),('L3','B4','IN',60),('L4','B4','IN',50),('L5','B7','OUT',20)]
    ingest(c,pd.DataFrame(docs),'invoices');ingest(c,pd.DataFrame(bank,columns=['transaction_id','reference','direction','amount_vnd']).assign(transaction_date='2026-01-02'),'bank_transactions');ingest(c,pd.DataFrame(ledger,columns=['entry_id','transaction_id','direction','amount_vnd']).assign(entry_date='2026-01-02'),'ledger_cash')
    assert dict(c.execute('select document_id,status from document_reconciliation'))=={'I1':'paid','I2':'partial','I3':'overpaid','I4':'unpaid'}
    assert dict(c.execute('select transaction_id,status from bank_reconciliation'))=={'B1':'matched','B2':'amount_mismatch','B3':'bank_only','B4':'matched','B5':'bank_only','B6':'bank_only','B7':'ledger_only'}
    assert c.execute('select count(*) from unallocated_bank').fetchone()[0]==2
    assert c.execute('select revenue_vnd,net_cash_vnd from monthly_finance').fetchone()==(400,250)
    c.close()

def test_synthetic_truth(tmp_path):
    raw=tmp_path/'raw';out=tmp_path/'out';generate(raw,n_invoices=200,n_expenses=50);summary=run(raw,out,True)
    truth=pd.read_csv(raw/'bank_truth.csv'); result=pd.read_csv(out/'bank_reconciliation.csv');m=truth.merge(result,on='transaction_id',validate='one_to_one');assert len(m)==len(truth);assert (m.expected_status==m.status).all();assert summary['bank_status']['ledger_only']==20
