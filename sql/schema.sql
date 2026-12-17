-- SQLite baseline. Integer VND; no floating-point money. All dates ISO-8601.
CREATE TABLE IF NOT EXISTS invoices (
 invoice_id TEXT PRIMARY KEY, invoice_date TEXT NOT NULL, due_date TEXT NOT NULL,
 customer_id TEXT NOT NULL, category TEXT NOT NULL, amount_vnd BIGINT NOT NULL CHECK(amount_vnd>0));
CREATE TABLE IF NOT EXISTS expenses (
 expense_id TEXT PRIMARY KEY, expense_date TEXT NOT NULL, due_date TEXT NOT NULL,
 supplier_id TEXT NOT NULL, category TEXT NOT NULL, amount_vnd BIGINT NOT NULL CHECK(amount_vnd>0));
CREATE TABLE IF NOT EXISTS bank_transactions (
 transaction_id TEXT PRIMARY KEY, transaction_date TEXT NOT NULL, reference TEXT NOT NULL,
 direction TEXT NOT NULL CHECK(direction IN ('IN','OUT')), amount_vnd BIGINT NOT NULL CHECK(amount_vnd>0));
CREATE TABLE IF NOT EXISTS ledger_cash (
 entry_id TEXT PRIMARY KEY, transaction_id TEXT NOT NULL, entry_date TEXT NOT NULL,
 direction TEXT NOT NULL CHECK(direction IN ('IN','OUT')), amount_vnd BIGINT NOT NULL CHECK(amount_vnd>0));
CREATE INDEX IF NOT EXISTS ix_bank_reference ON bank_transactions(reference,direction);
CREATE INDEX IF NOT EXISTS ix_ledger_tx ON ledger_cash(transaction_id);
CREATE TABLE IF NOT EXISTS ingest_audit (
 batch_id TEXT PRIMARY KEY, source TEXT NOT NULL, payload_hash TEXT NOT NULL,
 accepted INTEGER NOT NULL, rejected INTEGER NOT NULL, repeated INTEGER NOT NULL, created_at TEXT NOT NULL);
