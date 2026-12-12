# InvoiceFlow reviewer guide

Allow 10–15 minutes after account setup. Use fictional billing details. Public links grant anyone with the link access to that invoice. Keep them out of screenshots. Do not use real client information.

[Screenshot walkthrough](docs/screenshots/README.md) · [Sample PDF](docs/screenshots/INV-1001.pdf)

The supplied INV-1001 shows the initial draft before step 4. Your account will generate its own invoice number. DEMO-2001 is a separate example of publication and payment.

## Access and account setup

1. Open the [live website](https://invoiceflow-two-zeta.vercel.app) and [health check](https://invoiceflow-28ev.onrender.com/health). Expect `healthy` and both database flags true. Allow time for the service to start.
2. Choose **Get Started Free** or **Sign in** followed by **Create an account**. Enter an email address you control and a unique password, then select **Create account**. On **Check your email**, open the latest confirmation link. If necessary, use **Resend confirmation** and check spam. Return to **Sign in** with the same password. Registering again does not reset an existing password.
3. For a provided reviewer account, request a fresh invitation or time-limited password-manager share directly from the maintainer. Confirm that previous passwords and sessions have been revoked. No existing reviewer login was verified during this audit.
4. Check the signed-in dashboard. Record the starting invoice count. Use the sidebar for navigation if a direct route redirects at startup.

## Browser exercise

Select **New invoice**. Enter Northwind Demo, one hour of consulting at 25000, INR, 18% tax and zero discount. Clear and retype the fields. Expect 25000 and 18 without extra leading zeros, and a total of ₹29,500. Leave the number blank and save. The first generated number for an empty account is INV-1001.

Open the saved invoice. Select **PDF** and check the ₹ symbol next to prices and total. Change quantity to 1.5, save and reopen. Expect ₹44,250. Search for Northwind, filter by Draft and confirm the row remains visible. To test duplication and deletion, duplicate the draft and delete only the newly numbered copy.

## Connect Claude

1. Use a Claude account that can add custom remote connectors. In the InvoiceFlow sidebar select **Connect Claude** and copy the URL.
2. In Claude settings open Connectors or Integrations and add a custom connector. Name it InvoiceFlow and use `https://invoiceflow-28ev.onrender.com/mcp`. Do not paste a Supabase token or API key.
3. Connect and complete authorization in the browser with the same InvoiceFlow account. If the dashboard appears instead of the authorization page, sign out of InvoiceFlow and restart the flow. Return to Claude, enable the connector and check that all six tools appear.
4. Start a new conversation. Review tool names, arguments and results before accepting actions. Record the returned invoice number and keep the ID in the conversation.

## Six-tool acceptance run

Use these prompts in order. If several records have the same client, specify the ID returned by the first call. Do not repeat a creation call without checking the invoice list.

| Step | Exact prompt | Expected result |
|---|---|---|
| 1 · `create_invoice` | “Use InvoiceFlow to create one INR draft for ABC Technologies, issued 12 December 2026 and due 27 December 2026. Add one each of UI design at 10000, frontend development at 20000 and deployment at 5000. Apply 18% tax and zero discount. Generate the number and return its ID, number and total.” | New Draft, ₹41,300. Save the ID for later steps. |
| 2 · `list_invoices` | “List my Draft invoices in InvoiceFlow and identify the number you just created.” | The new number appears in the owner's list. |
| 3 · `get_invoice` | “Get that invoice by its ID and show all three lines, subtotal and tax.” | ₹35,000 subtotal, ₹6,300 tax. |
| 4 · `update_invoice` | “Use the full stored invoice, keep all three lines, client, dates, currency, notes and tax. Set the discount amount to 1000 and save the same invoice.” | Same ID, ₹34,000 taxable, ₹6,120 tax, ₹40,120 total. |
| 5 · `publish_invoice` | “Publish that invoice once and show the public URL.” | Unpaid. Open the returned link privately without a session and download the PDF. |
| 6 · `mark_invoice_paid` | “Record that invoice as Paid in InvoiceFlow and confirm its status.” | Paid. Reopen Invoices and select Paid. Confirm the same invoice and ₹40,120. |

Reopen the dashboard to fetch current data. With no other activity, the paid amount should increase by ₹40,120 compared with immediately before step 6. **Do not use the list copy-link control after marking Paid.** It publishes again, resets status to Unpaid and changes the link.

Optional second run in a separate test account — “Create a USD draft for Sample Studio dated 12 December 2026, due 27 December 2026, for 2.5 hours of design at 100 each, no tax or discount.” Expect $250.00 in the PDF. The web UI still uses ₹. Verify that the first account's private draft does not appear in the second account's list. Remove only your own synthetic records after review.

## Troubleshooting

| Observation | Action |
|---|---|
| Password rejected for an existing account | Choose **Forgot password?**, request a reset link, open the newest email, enter the new password twice and sign in again. Update any saved browser password. |
| Login returns to sign-in | Check the confirmation email and spam folder, then sign in again. Request a new invitation if needed. |
| MCP URL returns 401 in a browser | Expected without authentication. Use the connector and complete OAuth. |
| Authorization state expired or tools stopped working after deployment | Disconnect, start a new authorization and reconnect. Grants live in memory. |
| Tool reports a missing invoice | Confirm the account and use the stored UUID rather than the display number. |
| An edit removed a line | Update replaces the full list. Retrieve the invoice and provide every intended line. |
| Browser data looks stale | Leave and reopen the list or dashboard. Check the status filter. |
| Public link fails | Use the latest returned URL. Republishing invalidates older links. |
| API or PDF fails | Check health flags and sign-in. Record time, operation and HTTP status. Redact tokens and client data from evidence. |

## Final evaluation checklist

- [ ] Account creation, confirmation if enabled, login and logout checked.
- [ ] Manual creation, numeric editing, persistence, search, filter, duplicate and deletion checked.
- [ ] Six tools visible and invoked in Claude with a successful creation result.
- [ ] Stored ID, totals and dates match across Claude and the website.
- [ ] Published URL and PDF work in a signed-out browser.
- [ ] Paid filter and refreshed dashboard agree.
- [ ] Separate test account cannot see the first account's private draft.
- [x] Redacted screenshots and sample PDF included.
- [ ] Record the 3–5 minute walkthrough.
- [ ] Reviewer access and test data retired after evaluation.
