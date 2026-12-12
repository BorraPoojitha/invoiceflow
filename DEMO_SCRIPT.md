# InvoiceFlow demonstration | 4 minutes 40 seconds

**Before recording** use a confirmed test account, a clean browser profile and fictional invoices. Open the website, Claude settings and a private browsing window. Check [health](https://invoiceflow-28ev.onrender.com/health). Hide password entry, autofill, OAuth state, public tokens and personal account details. Cut waiting time while preserving the actual order of events. Use a real Claude run for every displayed result.

[Visual references](docs/screenshots/README.md) · [Claude result](docs/screenshots/08-claude-draft.png) · [Sample PDF](docs/screenshots/INV-1001.pdf)

The supplied draft shows the amount before the discount. Use the actual invoice number generated during recording.

## 0:00–0:25 · Introduction

**Screen** Show the landing page and example invoice.

**Narration** “I built InvoiceFlow for freelancers who agree on work in conversation and then retype it into billing software. A changed price can leave the spreadsheet, PDF and chat out of sync. I'll show how a browser and Claude can work with one saved invoice.”

## 0:25–0:50 · Login and dashboard

**Screen** Select Sign in, pause capture for credentials and resume on Dashboard. Point to the four summary cards and recent invoices.

**Narration** “Supabase authenticates my account. I can see how much I've invoiced, how much I've recorded as paid, what's outstanding and how many invoices I have. Drafts are included in these figures.”

## 0:50–1:25 · Manual creation and PDF

**Screen** Choose New invoice. Enter Northwind Demo, consulting, quantity 1, price 25000, tax 18 and no discount. Show ₹29,500, save, then select PDF and zoom in on the total.

**Narration** “I can leave the invoice number blank and let the service assign it. These inputs update the preview immediately. Saving calculates the authoritative amount on the server. The PDF includes the rupee symbol in both the line price and bold total.”

## 1:25–1:55 · Connector setup

**Screen** Copy the endpoint from Connect Claude. In Claude settings add InvoiceFlow as a remote connector with `https://invoiceflow-28ev.onrender.com/mcp`. Complete OAuth off camera and show the six tools. Sign out of the website before connecting if an existing session interferes.

**Narration** “The connector uses OAuth to associate tool calls with my InvoiceFlow account. Claude can work with invoices through six operations. I never put a database credential into the conversation.”

## 1:55–2:35 · Create through Claude

**Screen** Paste the prompt below, review the tool arguments, approve creation and highlight the returned number and total.

> Use InvoiceFlow to create one INR draft for ABC Technologies, issued 12 December 2026 and due 27 December 2026. Add one each of UI design at 10000, frontend development at 20000 and deployment at 5000. Apply 18% tax and zero discount. Generate the number and return its ID, number and total.

**Narration** “Claude converts the description into structured lines. The invoice service calculates a ₹35,000 subtotal and ₹6,300 tax. The saved draft totals ₹41,300.”

## 2:35–3:10 · Retrieve, edit and synchronize

**Screen** Run the next prompts in sequence. Confirm list, get and update results. Reopen Invoices on the website, search ABC and open the matching number.

> List my Draft invoices in InvoiceFlow, then get the invoice you just created by its ID and show its three lines.

> Update that same invoice using its full stored details. Keep all three lines and 18% tax. Set the discount amount to 1000.

**Narration** “A thousand-rupee discount brings the taxable amount to ₹34,000. The new total is ₹40,120. When I reopen the invoice list, the website reads the same saved record.”

## 3:10–3:45 · Publish and record payment

**Screen** Run the first prompt. Open the returned link in the private window and show the PDF. Run the second prompt, then reopen the website and filter by Paid.

> Publish that invoice once and return its public URL.

> Mark that same invoice paid in InvoiceFlow and confirm its status.

**Narration** “Publishing sets the invoice to Unpaid and gives me a link for the recipient. Once payment arrives outside InvoiceFlow, I record it as Paid. Here is the same invoice in the Paid list.”

## 3:45–4:15 · Engineering

**Screen** Show the architecture diagram in the README and the refreshed dashboard.

**Narration** “React, Vite and Tailwind run on Vercel. Render hosts FastAPI and FastMCP. Both use one Python invoice service, Supabase Postgres and the same decimal calculations. ReportLab generates the PDF on demand. Claude interprets the prompt and the backend checks ownership.”

## 4:15–4:40 · Closing

**Screen** Return to the invoice number and final amount. End on the website address.

**Narration** “We created a draft, corrected the price, shared it and recorded payment. My next priorities are stronger publication controls, persistent connector sessions and payment reminders. Thank you for watching.”

For a founder presentation, introduce yourself with your own verified background and previous work. Use [ASSIGNMENT.md](ASSIGNMENT.md) for the proposed pricing and acquisition plan. Avoid presenting proposed subscriptions as live billing.
