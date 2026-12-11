# InvoiceFlow — From Conversation to Payment

## Business problem
Freelancers and small agencies repeatedly copy invoice details out of chat and documents into billing tools. This causes calculation mistakes, slow publishing, weak payment follow-up, and disconnected data.

## Target customers
Independent consultants, creative agencies, web developers, small service businesses, and finance teams serving 1–20 people.

## Unique value proposition
InvoiceFlow lets customers use Claude they already subscribe to. Claude performs the natural-language reasoning and calls validated MCP tools; InvoiceFlow owns storage, deterministic totals, editing, public sharing, PDF delivery, and payment tracking without charging for AI inference.

## Why InvoiceFlow instead of Claude alone
Claude cannot reliably provide durable invoice ownership, row-level access, public secure links, PDF rendering, invoice history, status workflows, editing, or payment reporting. InvoiceFlow provides the operational system of record while Claude remains the conversational interface.

## Technical architecture
React/Vite/Tailwind frontend → Supabase Auth + PostgreSQL → FastAPI REST/PDF services → FastMCP Streamable HTTP at `/mcp` → Claude remote MCP connector. Supabase RLS protects direct database access; the backend also validates ownership before mutations.

## Cost estimate per customer
Assumptions: low-activity freelancer, 25 invoices/month, 100 PDF views/month, hosted on Supabase Free/low tier and Render/Vercel managed free or starter tiers.
- Marginal database/storage: ₹3–₹12/month
- Compute allocation: ₹5–₹25/month
- PDF/CDN/network: ₹2–₹8/month
- AI inference: ₹0 to customer-paid Claude subscription
- Blended target cost: approximately ₹10–₹45/month per active customer at MVP scale.

## Pricing strategy
Free is a 5-invoice-per-month acquisition tier. Pro at ₹499/month is the target conversion plan. Business at ₹1,499/month is a future team/branding/reporting tier. No subscription billing is implemented in this MVP.

## First 100 customers
1. Direct outreach to 20 freelancer communities, agencies, and indie developer groups.
2. Publish a one-minute Claude invoice demo and live public-invoice example.
3. Partner with three accounting/creator communities for referral workshops.
4. Offer founders a 90-day Pro trial in exchange for feedback and a testimonial.
5. Convert users with MCP-usage prompts and no additional AI inference charge.

## One-year roadmap
- Launch live MVP and reviewer program
- Add payment reminders and overdue automation
- Add business profile and branding
- Add CSV/export and invoice analytics
- Add billing, usage limits, and team roles
- Integrate UPI/payment provider links

## Three-year roadmap
- Multi-company/workspace platform
- E-invoicing and regional tax templates
- AR aging, receivables forecasting, and reconciliation
- Accountant collaboration and approvals
- Team permissions, audit logs, and SSO
- International currencies and compliance expansion

## Live application URL
`LIVE_APPLICATION_URL=https://invoiceflow-two-zeta.vercel.app`

## MCP URL
`MCP_URL=https://invoiceflow-28ev.onrender.com/mcp`

Backend health, database persistence, public sharing, PDF, and payment workflows have been verified over HTTPS. Direct Claude UI creation requires the manual connector test described in the README.

## Reviewer login instructions
Live reviewer account:
- Email: `invoiceflow-assignment-ca1134b9418e4cc3adbd281381ec5587@example.com`
- Password: `InvoiceFlow-Reviewer-2026!`

Open the live website, select Sign In, and enter these credentials. The account is stored in Supabase Auth and can create, edit, publish, delete, and track invoices.

## Verified deployment status
- Frontend: `https://invoiceflow-two-zeta.vercel.app` — verified HTTP 200.
- Backend: `https://invoiceflow-28ev.onrender.com` — health and docs verified over HTTPS.
- MCP: `https://invoiceflow-28ev.onrender.com/mcp` — HTTPS transport and all six tools verified.
- Database: live invoice create, update, publish, public PDF, paid status, and cross-user ownership isolation verified.
- Direct Claude application invoice creation: manual custom-connector step remains; it must be completed and visually verified in the Claude UI before being claimed in the final submission.

## Original requirements gap review
Implemented: landing page, Supabase authentication, dashboard, invoice CRUD, deterministic totals, publish/public links, public PDF, paid status, MCP tools, RLS, migrations, deployment configs, tests, and live HTTPS hosting.

Still future or not fully implemented: subscription billing and plan enforcement, automatic overdue status updates, full business-profile editor, team roles, custom branding, advanced reporting, and a browser UI for users to enter an MCP bearer token. These are clearly separated from the working MVP core.
