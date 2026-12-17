DROP VIEW IF EXISTS monthly_finance;
CREATE VIEW monthly_finance AS
WITH events AS (
 SELECT substr(invoice_date,1,7) AS month,amount_vnd AS revenue,0 AS expense,0 AS cash_in,0 AS cash_out FROM invoices
 UNION ALL SELECT substr(expense_date,1,7),0,amount_vnd,0,0 FROM expenses
 UNION ALL SELECT substr(transaction_date,1,7),0,0,CASE WHEN direction='IN' THEN amount_vnd ELSE 0 END,
 CASE WHEN direction='OUT' THEN amount_vnd ELSE 0 END FROM bank_transactions)
SELECT month,SUM(revenue) AS revenue_vnd,SUM(expense) AS expense_vnd,SUM(revenue)-SUM(expense) AS operating_result_vnd,
 SUM(cash_in) AS cash_in_vnd,SUM(cash_out) AS cash_out_vnd,SUM(cash_in)-SUM(cash_out) AS net_cash_vnd FROM events GROUP BY month;
