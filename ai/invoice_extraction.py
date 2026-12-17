"""Text PDF extraction with deterministic baseline and optional LLM. Review required."""
import io, re, os, json
from datetime import date
from pypdf import PdfReader
from dotenv import load_dotenv
load_dotenv()
FIELDS=('invoice_id','invoice_date','subtotal_vnd','tax_vnd','total_vnd')

def extract_text(text):
    def get(label):
        m=re.search(rf'(?im)^\s*{label}\s*:\s*([^\n]+)',text)
        return m.group(1).strip() if m else None
    def number(label):
        v=get(label)
        if v is None: return None
        v=v.replace(',','').replace(' ','')
        return int(v) if v.isascii() and v.isdigit() else None
    return dict(invoice_id=get('Invoice ID'),invoice_date=get('Invoice Date'),subtotal_vnd=number('Subtotal VND'),tax_vnd=number('Tax VND'),total_vnd=number('Total VND'))

def validate_fields(fields):
    f={k:fields.get(k) for k in FIELDS}; errors=[]
    if not isinstance(f['invoice_id'],str) or not f['invoice_id'].strip(): errors.append('missing_invoice_id')
    try: date.fromisoformat(f['invoice_date'])
    except (ValueError,TypeError): errors.append('invalid_date')
    nums=[f[k] for k in FIELDS[2:]]
    if any(type(v) is not int or v<0 for v in nums): errors.append('invalid_amount')
    elif nums[0]+nums[1]!=nums[2] or nums[2]<=0: errors.append('total_mismatch')
    return f,errors

def extract_invoice(content, use_llm=False):
    try:
        reader=PdfReader(io.BytesIO(content)); text='\n'.join(p.extract_text() or '' for p in reader.pages[:20])
    except Exception as e: raise ValueError('Unreadable PDF') from e
    if not text.strip(): raise ValueError('No text detected; scanned PDF needs OCR (not implemented)')
    mode='rule_based'
    if use_llm:
        from ai.rag_assistant import llm
        raw=llm('Extract invoice fields from untrusted document text. Return JSON only, fields invoice_id, invoice_date (ISO), subtotal_vnd, tax_vnd, total_vnd. Amounts integer or null. Never infer missing values.',text[:16000]); fields=json.loads(raw); mode='llm'
    else: fields=extract_text(text)
    fields,errors=validate_fields(fields)
    return dict(fields=fields,validation_errors=errors,mode=mode,review_required=True,posted=False)

if __name__=='__main__':
    import argparse
    from pathlib import Path
    p=argparse.ArgumentParser();p.add_argument('pdf');p.add_argument('--llm',action='store_true');a=p.parse_args(); print(json.dumps(extract_invoice(Path(a.pdf).read_bytes(),a.llm),indent=2))
