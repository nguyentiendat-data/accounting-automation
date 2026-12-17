# n8n integration — importable templates (not executed here)

Both JSON files are inactive until imported and configured. n8n runtime, IMAP credentials and live email delivery were not available when this repository was generated. Python API endpoints have been tested separately. Do not claim end-to-end n8n/email deployment until you run the test below.

1. Start API: `python -m uvicorn src.api:app --host 0.0.0.0 --port 8000` on a private local development network only. With n8n installed directly on the same host, change both HTTP nodes to `http://127.0.0.1:8000`. For Docker on Windows/macOS, `host.docker.internal` is configured by default in the workflow. On Linux Docker configure host-gateway or a shared network. Do not expose unauthenticated endpoints publicly.
2. Import `accounting_workflow.json` in n8n. Open the Webhook node and listen for a test event. Send a multipart file (field name `file`):

   ```powershell
   curl.exe -X POST -F "file=@data/raw/email_invoice_batch.xlsx" http://localhost:5678/webhook-test/accounting-invoice
   ```

   Verify the webhook binary output has property `file`. If your installed n8n version names it differently, change the HTTP Request binary input field accordingly. The second HTTP node refreshes CSV reports; rebuild the static dashboard separately with `python -m dashboard.build_dashboard`. The demo attachment contains five existing invoice IDs, so a seeded database should return repeated or replayed rows, not additional revenue. A new database accepts five rows.
3. `email_workflow.json` is an optional IMAP template. Configure an IMAP credential and confirm that the trigger outputs binary attachments. The Code node accepts only CSV/XLSX; this demo assumes those files follow the invoice schema. In production route by attachment type and sender, scan files, add secure credentials, explicit error handling and review queue. Multiple attachments may trigger several refresh calls; use a single scheduled refresh for production. No real email is sent by the template.
4. If `INGEST_API_KEY` is configured, set the `X-API-Key` header using n8n credentials for both HTTP nodes. Use webhook authentication for non-local endpoints. Never put secrets in exported JSON.
5. Test valid, repeated, conflicting, and malformed batches. Record screenshots and actual run outcomes. The API does not push into a real accounting system; it stages rows in SQLite.

Official documentation: https://docs.n8n.io/ and https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.httprequest/
