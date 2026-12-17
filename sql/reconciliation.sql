DROP VIEW IF EXISTS bank_reconciliation;
CREATE VIEW bank_reconciliation AS
WITH l AS (SELECT transaction_id, SUM(CASE WHEN direction='IN' THEN amount_vnd ELSE -amount_vnd END) AS ledger_vnd,
 COUNT(*) AS ledger_rows FROM ledger_cash GROUP BY transaction_id),
keys AS (SELECT transaction_id FROM bank_transactions UNION SELECT transaction_id FROM l),
x AS (SELECT k.transaction_id,b.transaction_date,b.reference,b.direction,
 CASE WHEN b.direction='IN' THEN b.amount_vnd WHEN b.direction='OUT' THEN -b.amount_vnd END AS bank_vnd,
 l.ledger_vnd,l.ledger_rows FROM keys k LEFT JOIN bank_transactions b ON k.transaction_id=b.transaction_id
 LEFT JOIN l ON k.transaction_id=l.transaction_id)
SELECT *, COALESCE(bank_vnd,0)-COALESCE(ledger_vnd,0) AS difference_vnd,
 CASE WHEN bank_vnd IS NULL THEN 'ledger_only' WHEN ledger_vnd IS NULL THEN 'bank_only'
 WHEN bank_vnd<>ledger_vnd THEN 'amount_mismatch' ELSE 'matched' END AS status FROM x;
DROP VIEW IF EXISTS document_reconciliation;
CREATE VIEW document_reconciliation AS
WITH docs AS (SELECT invoice_id AS document_id,'IN' AS direction,invoice_date AS issue_date,due_date,amount_vnd FROM invoices
 UNION ALL SELECT expense_id,'OUT',expense_date,due_date,amount_vnd FROM expenses),
pay AS (SELECT reference,direction,SUM(amount_vnd) AS paid_vnd,COUNT(*) AS payment_count FROM bank_transactions WHERE reference<>'' GROUP BY reference,direction)
SELECT d.*,COALESCE(p.paid_vnd,0) AS paid_vnd,COALESCE(p.payment_count,0) AS payment_count,
 d.amount_vnd-COALESCE(p.paid_vnd,0) AS outstanding_vnd,
 CASE WHEN p.paid_vnd IS NULL THEN 'unpaid' WHEN p.paid_vnd<d.amount_vnd THEN 'partial'
 WHEN p.paid_vnd>d.amount_vnd THEN 'overpaid' ELSE 'paid' END AS status
 FROM docs d LEFT JOIN pay p ON d.document_id=p.reference AND d.direction=p.direction;
DROP VIEW IF EXISTS unallocated_bank;
CREATE VIEW unallocated_bank AS
SELECT b.* FROM bank_transactions b LEFT JOIN document_reconciliation d
 ON b.reference=d.document_id AND b.direction=d.direction WHERE d.document_id IS NULL;
