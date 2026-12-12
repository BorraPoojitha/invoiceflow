# InvoiceFlow in screenshots

**INV-1001** follows a Claude request into the InvoiceFlow editor and PDF. **DEMO-2001** follows a separate manual entry through publication and payment.

[Project overview](../../README.md) · [Report](../../PROJECT_REPORT.md) · [Original PDF](INV-1001.pdf)

## Access and dashboard

### 01 · Landing page

The public site introduces invoice creation by conversation and previews the ABC Technologies example.

![Landing page](01-landing.png)

### 02 · Sign-in and account recovery

Returning users can sign in or request a password reset. New users can register from the same page.

![Sign-in and account recovery](02-sign-in.png)

### 03 · Supabase confirmation email

The inbox shows a delivered confirmation request. The image does not establish whether the recipient followed the link.

![Supabase confirmation email](03-confirmation-email.png)

### 04 · Dashboard with 16 invoices

The dashboard reconciles ₹10,67,310 invoiced against ₹3,56,950 paid and ₹7,10,360 outstanding.

![Dashboard with 16 invoices](04-dashboard.png)

### 05 · Invoice list and status controls

The list shows Draft, Unpaid and Paid invoices with client, amount, due date and row actions.

![Invoice list and status controls](05-invoices.png)

## From Claude to a downloadable invoice

### 06 · InvoiceFlow connector instructions

InvoiceFlow provides the remote MCP address, setup steps, six tool names and a sample prompt.

![InvoiceFlow connector instructions](06-connect-claude.png)

### 07 · Connected tools in Claude

Claude reports a connected InvoiceFlow server and lists all six tools.

![Connected tools in Claude](07-claude-tools.png)

### 08 · Claude creates INV-1001

Claude saves the ABC Technologies draft with UI design, frontend development and deployment. The total is ₹41,300 including 18% GST.

![Claude creates INV-1001](08-claude-draft.png)

### 09 · INV-1001 in the web editor

The invoice number, client, dates, three lines and total match the Claude result. The editor shows zero discount.

![INV-1001 in the web editor](09-editor.png)

### 10 · PDF of INV-1001

The [original PDF](INV-1001.pdf) shows ₹35,000 subtotal, ₹6,300 tax and ₹41,300 total.

![PDF of INV-1001](10-invoice-pdf.png)

## From manual entry to payment

### 11 · Manual entry and live preview

The separate Northwind Demo invoice DEMO-2001 includes a ₹25,000 workshop and ₹4,500 tax.

![Manual entry and live preview](11-manual-draft.png)

### 12 · Published invoice in a signed-out browser

The recipient can view DEMO-2001 and download its PDF without signing in.

![Published invoice in a signed-out browser](12-public-invoice.png)

### 13 · Search and Paid filter

Searching for DEMO-2001 with Paid selected returns the same ₹29,500 invoice.

![Search and Paid filter](13-paid-filter.png)

## Image sources

Images 02–09 were supplied by the project owner. The public copies hide sign-in details and the invoice UUID and omit Claude sidebar history. Image 10 renders the supplied PDF. Images 01 and 11–13 were captured from the live website. The temporary Northwind account and its invoice were removed after capture.
