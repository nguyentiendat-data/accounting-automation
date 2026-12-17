"""Deterministic synthetic e-commerce invoices, expenses, bank and ERP cash ledger.
No customer data, real company, or real tax policy is represented.
"""
from pathlib import Path
import random
from datetime import date, timedelta
import pandas as pd
ROOT = Path(__file__).resolve().parents[1]

def generate(out=ROOT/'data/raw', seed=42, n_invoices=3000, n_expenses=1000):
    out=Path(out); out.mkdir(parents=True, exist_ok=True)
    rng=random.Random(seed); invoices=[]; expenses=[]; bank=[]; ledger=[]; truth=[]
    start=date(2026,1,1); cutoff=date(2026,11,30)
    def day(): return start+timedelta(days=rng.randrange(310))
    def tx(ref, amount, dt, direction, scenario):
        i=f'B{len(bank)+1:06d}'
        bank.append(dict(transaction_id=i,transaction_date=str(dt),reference=ref,direction=direction,amount_vnd=amount))
        # Independent ERP exceptions; no automatic update of ledger from imported bank.
        r=rng.random()
        if r<.035: status='bank_only'
        else:
            recorded=amount+10000 if r<.055 else amount
            ledger.append(dict(entry_id=f'L{len(ledger)+1:06d}',transaction_id=i,entry_date=str(dt),direction=direction,amount_vnd=recorded))
            status='amount_mismatch' if r<.055 else 'matched'
        truth.append(dict(transaction_id=i,expected_status=status,scenario=scenario))
    for k in range(n_invoices+n_expenses):
        inv=k<n_invoices; j=k+1 if inv else k-n_invoices+1
        ref=f'INV{j:05d}' if inv else f'EXP{j:05d}'
        dt=day(); amount=rng.randint(10,900)*10000; due=dt+timedelta(days=14)
        if inv:
            invoices.append(dict(invoice_id=ref,invoice_date=str(dt),due_date=str(due),customer_id=f'C{rng.randint(1,500):04d}',category=rng.choice(['Electronics','Home','Fashion']),amount_vnd=amount))
        else:
            expenses.append(dict(expense_id=ref,expense_date=str(dt),due_date=str(due),supplier_id=f'S{rng.randint(1,100):03d}',category=rng.choice(['COGS','Logistics','Marketing','Administration']),amount_vnd=amount))
        direction='IN' if inv else 'OUT'; r=rng.random(); pay_date=min(dt+timedelta(days=rng.randint(0,20)),cutoff)
        if r<.06: continue
        if r<.13: tx(ref,amount//2,pay_date,direction,'partial')
        elif r<.16: tx(ref,amount+10000,pay_date,direction,'overpaid')
        elif r<.29:
            tx(ref,amount//2,pay_date,direction,'split'); tx(ref,amount-amount//2,pay_date,direction,'split')
        else: tx(ref,amount,pay_date,direction,'full')
    for _ in range(45): tx('',rng.randint(5,100)*10000,day(),rng.choice(['IN','OUT']),'missing_reference')
    for k in range(20):
        ledger.append(dict(entry_id=f'L{len(ledger)+1:06d}',transaction_id=f'ERP_ONLY{k:04d}',entry_date=str(day()),direction='OUT',amount_vnd=100000))
    bank_raw=bank+[dict(x) for x in bank[:30]]
    bank_raw += [dict(transaction_id='BAD_DATE',transaction_date='not-a-date',reference='INV00001',direction='IN',amount_vnd=100000),dict(transaction_id='BAD_AMOUNT',transaction_date='2026-03-01',reference='INV00002',direction='IN',amount_vnd=-500),dict(transaction_id='BAD_DIR',transaction_date='2026-03-01',reference='INV00002',direction='SIDE',amount_vnd=500)]
    for name,rows in [('invoices',invoices),('expenses',expenses),('bank_transactions',bank_raw),('ledger_cash',ledger),('bank_truth',truth)]:
        pd.DataFrame(rows).to_csv(out/f'{name}.csv',index=False)
    # One realistic attachment for an ingestion demo; a subset of existing invoices.
    pd.DataFrame(invoices[:5]).to_excel(out/'email_invoice_batch.xlsx',index=False)
    return { 'invoices':len(invoices),'expenses':len(expenses),'bank_raw':len(bank_raw),'ledger_cash':len(ledger)}

if __name__=='__main__': print(generate())
