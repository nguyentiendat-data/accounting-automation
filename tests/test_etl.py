import pandas as pd
import pytest
from src.etl import connect,init,ingest
from src.validation import validate,integer_vnd

@pytest.fixture
def con(tmp_path):
    c=connect(tmp_path/'test.sqlite');init(c);yield c;c.close()

def invoice(id='I1',amount=100):
    return dict(invoice_id=id,invoice_date='2026-01-01',due_date='2026-01-15',customer_id='C1',category='Home',amount_vnd=amount)

@pytest.mark.parametrize('value',[None,'abc','1.1','NaN','Infinity',0,-1])
def test_invalid_money(value): assert integer_vnd(value) is None

def test_identical_duplicates():
    a,b=validate(pd.DataFrame([invoice(),invoice()]),'invoices');assert len(a)==1 and b.reason.tolist()==['identical_duplicate']

def test_conflicting_duplicates():
    a,b=validate(pd.DataFrame([invoice(),invoice(amount=200)]),'invoices');assert a.empty and len(b)==2

def test_bad_date():
    r=invoice();r['invoice_date']='bad';a,b=validate(pd.DataFrame([r]),'invoices');assert a.empty and 'invalid_invoice_date' in b.reason.iloc[0]

def test_idempotency(con):
    df=pd.DataFrame([invoice()]);assert ingest(con,df,'invoices')['accepted']==1
    assert ingest(con,df,'invoices')['replayed']; assert con.execute('select count(*) from invoices').fetchone()[0]==1

def test_conflicting_existing_record(con):
    ingest(con,pd.DataFrame([invoice()]),'invoices');r=ingest(con,pd.DataFrame([invoice(amount=200)]),'invoices');assert r['rejected']==1 and r['accepted']==0
    assert con.execute('select amount_vnd from invoices').fetchone()[0]==100

def test_batch_id_collision(con):
    ingest(con,pd.DataFrame([invoice()]),'invoices','batch');
    with pytest.raises(ValueError): ingest(con,pd.DataFrame([invoice(amount=200)]),'invoices','batch')

def test_missing_schema():
    with pytest.raises(ValueError): validate(pd.DataFrame([{'x':1}]),'invoices')
