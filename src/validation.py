"""Validate rows; reject all conflicting duplicate keys; drop identical repeats."""
import pandas as pd
from decimal import Decimal, InvalidOperation
SCHEMAS={
'invoices':('invoice_id',['invoice_date','due_date'],['customer_id','category']),
'expenses':('expense_id',['expense_date','due_date'],['supplier_id','category']),
'bank_transactions':('transaction_id',['transaction_date'],['reference','direction']),
'ledger_cash':('entry_id',['entry_date'],['transaction_id','direction'])}

def integer_vnd(value):
    try:
        d=Decimal(str(value).strip())
        if d.is_finite() and d==d.to_integral_value() and 0<d<=10**15: return int(d)
    except (InvalidOperation,ValueError,TypeError): pass
    return None

def validate(frame, kind):
    key, dates, fields=SCHEMAS[kind]; cols=[key,*dates,*fields,'amount_vnd']
    missing=set(cols)-set(frame.columns)
    if missing: raise ValueError(f'{kind}: missing columns {sorted(missing)}')
    rows=[]; errors=[]
    for idx, record in enumerate(frame[cols].to_dict('records'), start=2):
        r={k:('' if pd.isna(v) else str(v).strip()) for k,v in record.items()}; issue=[]
        if not r[key]: issue.append('missing_key')
        for d in dates:
            value=pd.to_datetime(r[d],format='%Y-%m-%d',errors='coerce')
            if pd.isna(value): issue.append('invalid_'+d)
            else: r[d]=value.strftime('%Y-%m-%d')
        if 'due_date' in r and not issue and r['due_date']<r[dates[0]]: issue.append('due_before_issue')
        for f in fields:
            if not r[f] and f!='reference': issue.append('missing_'+f)
        if 'direction' in r:
            r['direction']=r['direction'].upper()
            if r['direction'] not in ('IN','OUT'): issue.append('invalid_direction')
        r['amount_vnd']=integer_vnd(r['amount_vnd'])
        if r['amount_vnd'] is None: issue.append('invalid_amount')
        if issue: errors.append(dict(source=kind,row=idx,record_id=r[key],reason=';'.join(issue)))
        else: rows.append((idx,r))
    groups={}
    for idx,r in rows: groups.setdefault(r[key],[]).append((idx,r))
    valid=[]
    for k,group in groups.items():
        if any(r!=group[0][1] for _,r in group):
            for idx,_ in group: errors.append(dict(source=kind,row=idx,record_id=k,reason='conflicting_duplicate'))
        else:
            valid.append(group[0][1])
            for idx,_ in group[1:]: errors.append(dict(source=kind,row=idx,record_id=k,reason='identical_duplicate'))
    return pd.DataFrame(valid,columns=cols),pd.DataFrame(errors,columns=['source','row','record_id','reason'])
