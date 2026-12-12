# InvoiceFlow

InvoiceFlow gives freelancers and small agencies two ways to manage the same invoices. Enter line items in the React editor or describe the work to Claude. FastAPI and FastMCP use one service to calculate totals, store drafts, generate PDFs and record payment status.

[Live website](https://invoiceflow-two-zeta.vercel.app) · [Backend health](https://invoiceflow-28ev.onrender.com/health) · [REST docs](https://invoiceflow-28ev.onrender.com/docs) · [Reviewer guide](REVIEWER_GUIDE.md) · [Project report](PROJECT_REPORT.md) · [Demo script](DEMO_SCRIPT.md)

## Problem and proposed solution

A freelancer who agrees on a price in chat often types it again into a spreadsheet, a PDF and a payment tracker. A later change can leave the copies inconsistent. InvoiceFlow keeps one stored invoice behind the web editor, Claude tools and published view. Claude extracts the requested action. The backend owns arithmetic and persistence.

**Objectives** are to reduce re-entry, make totals reproducible, keep private operations scoped to the signed-in owner and let recipients read a published invoice without an account.

## Key features

- Email registration, password sign-in and sign-out through Supabase. Confirmation depends on project settings.
- Dashboard with invoiced, paid, outstanding, count and up to ten recent records. Drafts count toward invoiced and outstanding.
- Create, edit, duplicate and delete invoices. Search by client or number, case-insensitively, and filter by status.
- Automatic numbering from `INV-1001`, multiple lines, decimal inputs, percentage tax, fixed discount and live preview.
- Authenticated PDF downloads and public invoice pages with downloadable PDFs. Embedded Lato supports INR, USD, EUR and GBP.
- Publish as Unpaid and manually mark Paid. No money moves through the application.
- Six Claude tools over authenticated Streamable HTTP. Reopen the list or dashboard to fetch changes.

## Technology and architecture

| Layer | Implementation |
|---|---|
| Browser | React 18, React Router 7, TypeScript, Vite 6, Tailwind CSS 3, Supabase JS, Lucide, Sonner |
| API | Python 3.12, FastAPI 0.115.12, Uvicorn, Pydantic 2, HTTPX |
| Connector | FastMCP 2.13.3, OAuth authorization code with S256 PKCE, dynamic client registration |
| Persistence | Supabase Auth, Postgres, PostgREST, row-level security (RLS) |
| Documents and hosting | ReportLab 4.4.1, bundled Lato, Docker on Render, static SPA on Vercel |

```mermaid
flowchart LR
  Owner --> Web[React on Vercel]
  Web -->|Sign in| Auth[Supabase Auth]
  Web -->|Bearer| API[FastAPI on Render]
  Claude -->|OAuth| MCP[FastMCP at /mcp]
  API -->|Validate session| Auth
  API --> Service[InvoiceService]
  MCP --> Service
  Service -->|HTTPX and PostgREST| DB[(Supabase Postgres)]
  Recipient -->|Published link| Web
  Web -->|Public token| API
  API --> PDF[ReportLab]
```

## Repository map

```text
frontend/src/main.tsx       Entry point importing App.clean.tsx
frontend/src/App.clean.tsx  Active routes, editor, auth, connector and public view
frontend/src/App.tsx        Alternate implementation outside the active entry point
backend/main.py             HTTP routes, lifespan and MCP mount
backend/auth.py             Supabase session validation
backend/mcp_server.py       OAuth provider, identity resolution and six tools
backend/models.py           Request validation
backend/invoice_service.py  Calculations and PostgREST operations
backend/pdf.py, fonts/      PDF layout, Unicode fonts and license
supabase/migration.sql      Tables, grants, trigger and policies
tests/                      Automated service, PDF and OAuth tests
scripts/                    Optional integration utilities, some write live data
docs/screenshots/           Screenshot gallery and sample PDF
Dockerfile, render.yaml     Backend deployment
vite.config.ts, vercel.json Root build and SPA routing
```

## Database and identity

| Table | Key and relationship | Purpose |
|---|---|---|
| `profiles` | `id` references `auth.users.id` | Email and full name |
| `business_profiles` | `user_id` references user | Business identity and contact fields |
| `clients` | `user_id` references user | Name, email and address |
| `invoices` | User plus optional client | Dates, currency, amounts, status, public token, notes and payment instructions |
| `invoice_line_items` | `invoice_id` references invoice | Description, quantity, price, line total and ordering |

The signup trigger creates profile and business rows. User deletion cascades through owned rows. Client deletion clears the invoice reference. Invoice deletion cascades to lines. Invoice numbers are unique per user and public tokens are unique across invoices. See the [migration](supabase/migration.sql) and [report](PROJECT_REPORT.md) for policy details.

### Authentication and authorization

The browser attaches its Supabase access token to private REST requests. FastAPI asks Supabase `/auth/v1/user` for the UUID. The backend uses a privileged key for PostgREST, so service queries must enforce ownership even with RLS enabled. Private callers never choose the owner in a request body. Public API reads require a matching token and non-Draft status. Direct database reads use owner policies even for published records.

### Claude OAuth flow

1. The connector discovers resource and authorization metadata, registers a client and sends the redirect URI, state and S256 challenge.
2. The provider redirects to `/login?oauth_state=…`. The website uses a Supabase session to POST the state to `/oauth/authorize/complete`.
3. The backend binds the authenticated UUID to a five-minute code and returns the registered callback URL. The client exchanges the code and verifier at `/mcp/token`.
4. The provider issues an opaque one-hour access token and a refresh token. FastMCP retains the verified UUID in `claims.sub`. Each tool reads it from the request context and validates its UUID format.
5. Refresh rotates the grant while retaining its user and client. Registration, codes and grants live in process memory. Reconnect after a restart.

## MCP server and tool reference

Use `https://invoiceflow-28ev.onrender.com/mcp` as the remote connector URL. The stateless HTTP transport is mounted at `/mcp/`. All six tools require a validated access token and user UUID. The provider requires `read` and advertises `read write`. The current handlers do not separately require `write` for mutations. FastMCP supplies `ctx` internally.

### Shared invoice input

Both create and update take a complete `data` object. This example is the argument object for `create_invoice`.

```json
{
  "data": {
    "client": {"name": "ABC Technologies", "email": "billing@example.com"},
    "issue_date": "2026-12-12",
    "due_date": "2026-12-27",
    "currency": "INR",
    "line_items": [
      {"description": "UI design", "quantity": 1, "unit_price": 10000},
      {"description": "Frontend", "quantity": 1, "unit_price": 20000},
      {"description": "Deployment", "quantity": 1, "unit_price": 5000}
    ],
    "tax_percent": 18,
    "discount_amount": 0
  }
}
```

| Field | Type and validation |
|---|---|
| `client` | Required object. `name` is a string of 1–200 characters. `email` is an optional nullable string. |
| `issue_date`, `due_date` | Required dates. Use YYYY-MM-DD. No ordering constraint in the model. |
| `line_items` | Required array of at least one object. Each requires `description` of 1–500 characters, numeric `quantity > 0` and numeric `unit_price >= 0`. |
| `invoice_number` | Optional nullable string. Empty or omitted generates on create and preserves on update. |
| `currency` | Three-character string, default INR. The UI offers INR, USD, EUR and GBP. Other codes print as text in PDFs. |
| `tax_percent`, `discount_amount` | Numbers defaulting to zero. Tax is 0–100 inclusive. Discount is a nonnegative amount. |
| `notes`, `payment_instructions` | Optional nullable strings. |

### Tool contracts

Use the stored `id` as `invoice_id`, a required string on single-record operations. It identifies a database UUID, distinct from the displayed invoice number. All examples assume the connected owner's account. For prompts referring to a previous result, keep the same conversation.

| Tool and purpose | Caller input and checks | Successful output | Example Claude prompt |
|---|---|---|---|
| `create_invoice` saves an owned draft | `data` as above. Number must be unique for the owner. | `id`, `invoice_number`, `total_amount`, `status`, `dashboard_url` | “Create an INR draft for ABC Technologies, issue 12 Dec 2026, due 27 Dec 2026, one design service at 10000, 18% tax.” |
| `list_invoices` finds owned rows | Optional `status` string or null. Exact filter, no enum validation. Omit for all. | `count`, `invoices` array with client name and email, newest first | “List my Draft invoices.” |
| `get_invoice` retrieves details | `invoice_id` belonging to caller | Invoice row with `clients` and `invoice_line_items` | “Get the draft you just created and show its line items.” |
| `update_invoice` replaces details and lines | `invoice_id` plus full `data`. Same validation as create. Omitted optional fields can reset. | Updated detail row including client and lines | “Retrieve that invoice, retain all fields and lines, change the discount to 500 and save it.” |
| `publish_invoice` issues a sharing link | Owned `invoice_id`. Republishing rotates the token and sets Unpaid again. | `id`, `status`, `public_url` | “Publish that invoice once and return the link.” |
| `mark_invoice_paid` records payment | Owned `invoice_id`. No payment processor or prior-status check. | `id`, `status` | “Mark that invoice paid and confirm the status.” |

Malformed arguments can fail tool validation. Missing or foreign records return an error such as `Invoice not found`. Check for an `error` field before using a result. Never supply a password, access token or service key in a prompt.

## REST API

Base URL `https://invoiceflow-28ev.onrender.com`. Private routes accept `Authorization: Bearer <Supabase access token>`. For POST and PUT invoice bodies use the shared `data` object directly, without the MCP wrapper. JSON validation errors normally return 422, authentication failures 401, missing owned resources 404 and create/update service errors 400.

| Method | Path | Access and result |
|---|---|---|
| GET | `/health` | Public. Service state, database configuration and API key check |
| GET | `/api/dashboard` | Owner. `total_invoiced`, `total_paid`, `outstanding`, `total_invoices`, `recent` |
| GET | `/api/invoices?status=Draft` | Owner. Array of summaries, status optional |
| POST | `/api/invoices` | Owner. Create draft and return details |
| GET, PUT, DELETE | `/api/invoices/{invoice_id}` | Owner. Read, replace or delete. DELETE returns 204 |
| POST | `/api/invoices/{invoice_id}/duplicate` | Owner. Copy as new numbered draft |
| POST | `/api/invoices/{invoice_id}/publish` | Owner. Returns `invoice` and `public_url` |
| POST | `/api/invoices/{invoice_id}/paid` | Owner. Updated row |
| GET | `/api/invoices/{invoice_id}/pdf` | Owner. PDF attachment |
| GET | `/api/public/invoices/{token}` | Public. Published invoice and lines |
| GET | `/api/public/invoices/{token}/pdf` | Public. Inline PDF |
| POST | `/oauth/authorize/complete?state=…` | Supabase session. Returns `redirect_uri` |
| GET | `/.well-known/oauth-authorization-server/mcp`, `/.well-known/oauth-protected-resource/mcp` | Public OAuth discovery. Additional aliases in [main.py](backend/main.py) |
| POST, GET, POST, POST | `/mcp/register`, `/mcp/authorize`, `/mcp/token`, `/mcp/revoke` respectively | OAuth client registration, user authorization, exchange or refresh, and revocation |

## Local installation

Use Python 3.12, Node 22–24 and npm 10 or later. Commands below use PowerShell from the repository root. Keep private values in local files or hosting dashboards.

```powershell
git clone https://github.com/BorraPoojitha/invoiceflow.git
cd invoiceflow
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend/requirements.txt
npm ci --include=dev
Copy-Item backend/.env.example backend/.env
Copy-Item frontend/.env.example frontend/.env
```

Copy examples only on first setup. On Unix use `python3.12 -m venv .venv`, `.venv/bin/python` and `cp`. Use a separate test project to avoid writing production invoices.

### Supabase configuration

1. Create a Supabase project and run [migration.sql](supabase/migration.sql) in its SQL editor. For an existing deployment of the original schema, run [secure_published_invoices.sql](supabase/secure_published_invoices.sql) in the SQL editor instead. It updates permissions in one transaction and preserves invoices and sharing tokens. Run the [read-only check](supabase/verify_invoice_access.sql) afterward.
2. Enable email/password login. Set the site URL and permitted redirects for your frontend, including `http://localhost:5173` during development. Choose whether email confirmation is required.
3. Copy the project URL, browser-safe anon key and server-only service role key to their respective files. For direct MCP JWT validation the verifier expects ES256 signing and the configured issuer and audience.
4. Register a test user after applying the migration. If confirmation is enabled, follow the email link and sign in again. The confirmation screen offers resend and return to sign in. Allow the exact frontend /login URL in Auth redirect settings. For delivery to addresses outside your Supabase team, configure [custom SMTP](https://supabase.com/docs/guides/auth/auth-smtp) with a verified sender.

### Environment variables

See [backend example](backend/.env.example) and [frontend example](frontend/.env.example). Replace angle-bracket placeholders. Use origins without a trailing slash.

| Location | Variables | Example or meaning |
|---|---|---|
| Backend | `SUPABASE_URL`, `SUPABASE_ANON_KEY`, `SUPABASE_SERVICE_ROLE_KEY` | `https://<project>.supabase.co`, `<anon-key>`, `<server-only-key>` |
| Backend | `FRONTEND_URL`, `PUBLIC_APP_URL` | Allowed comma-separated origins and canonical frontend respectively. Both can use `http://localhost:5173` |
| Backend | `MCP_PUBLIC_URL` | `http://localhost:8000/mcp` locally, public HTTPS endpoint remotely |
| Backend | `MCP_JWKS_URI`, `MCP_JWT_ISSUER`, `MCP_JWT_AUDIENCE` | Project URL plus `/auth/v1/.well-known/jwks.json`, project URL plus `/auth/v1`, and `authenticated` |
| Backend | `ENVIRONMENT`, `PORT` | Set `production` remotely. Docker reads the hosting platform port or defaults to 8000 |
| Backend | `MCP_AUTH_TOKEN`, `DEV_USER_ID` | Optional local static credential and corresponding test UUID. Leave both unset remotely. Always configure JWKS for hosted OAuth |
| Browser | `VITE_SUPABASE_URL`, `VITE_SUPABASE_ANON_KEY`, `VITE_API_URL` | Same project and anon key, plus `http://localhost:8000`. All Vite variables are public |

Start the API from `backend` so the default dotenv search finds its file. In a second terminal run Vite from the repository root.

```powershell
cd backend
..\.venv\Scripts\python.exe -m uvicorn main:app --reload --port 8000
```

```powershell
npm exec -- vite --port 5173
```

Open `http://localhost:5173` and check `http://localhost:8000/health`. A remote Claude connector needs a reachable HTTPS deployment.

## Deployment

1. **Render** — connect the repository using [render.yaml](render.yaml) or a Docker web service with root context and [Dockerfile](Dockerfile). Supply backend settings, including `ENVIRONMENT=production` separately. Set `MCP_PUBLIC_URL` to the final API origin plus `/mcp`. The container starts `uvicorn backend.main:app`. Check `/health` and both database flags.
2. **Vercel** — import the repository root. [vercel.json](vercel.json) runs `npm ci --include=dev` and `vite build`, serves `dist` and rewrites SPA routes. Set the three browser variables with the Render origin as `VITE_API_URL`. Redeploy after browser variable changes.
3. **Cross-check** — set Render's `FRONTEND_URL` and `PUBLIC_APP_URL` to the Vercel origin. Update Supabase redirects. Check login, a private invoice, PDF and discovery metadata. Keep one backend process while grants are in memory.

## Claude connector setup

1. Sign up, complete any required email confirmation and test sign-in. Open **Connect Claude** to copy the endpoint.
2. In Claude settings find Connectors or Integrations, add a custom remote connector named InvoiceFlow and paste `https://invoiceflow-28ev.onrender.com/mcp`.
3. Connect, authenticate on the InvoiceFlow authorization screen and return to Claude. If a previous session redirects to the dashboard, sign out of InvoiceFlow and restart the connector flow.
4. Enable the connector in a conversation, check the six names above and ask “List my Draft invoices.” Approve intended actions only. Follow the [reviewer walkthrough](REVIEWER_GUIDE.md) for a complete run.

## Testing and verification

```powershell
.\.venv\Scripts\python.exe -m pytest tests -q
npm run build
npm --prefix frontend ci --include=dev
npm --prefix frontend run build
```

The root build matches Vercel. The separate frontend build also runs TypeScript. The [test matrix](PROJECT_REPORT.md#verification-record) separates automated checks, prior integration runs and outstanding evidence. Optional live scripts are outside pytest. Review their destinations before use as they can create users and invoices. The optional `scripts/test_oauth_full.py` and `scripts/verify_production.py` read `INVOICEFLOW_TEST_EMAIL` and `INVOICEFLOW_TEST_PASSWORD` from the process environment. Supply disposable values privately. These scripts use the live Render service and the Supabase project in `backend/.env`. Other legacy scripts contain machine-specific paths. None are required for local pytest.

## Screenshots

**INV-1001** follows a Claude request into the InvoiceFlow editor and PDF. **DEMO-2001** follows a separate manual entry through publication and payment.

[View all 13 images](docs/screenshots/README.md) · [Download INV-1001 (PDF)](docs/screenshots/INV-1001.pdf)

![Dashboard with 16 invoices](docs/screenshots/04-dashboard.png)

### From a Claude prompt to a saved draft

Claude created INV-1001 for ABC Technologies. The editor shows the same three items, ₹6,300 in tax and a ₹41,300 total.

![Claude creates INV-1001](docs/screenshots/08-claude-draft.png)

![INV-1001 in the web editor](docs/screenshots/09-editor.png)

<details>
<summary>Landing page, sign-in and confirmation email</summary>

### 01 · Landing page

The public site introduces invoice creation by conversation and previews the ABC Technologies example.

![Landing page](docs/screenshots/01-landing.png)

### 02 · Sign-in and account recovery

Returning users can sign in or request a password reset. New users can register from the same page.

![Sign-in and account recovery](docs/screenshots/02-sign-in.png)

### 03 · Supabase confirmation email

The inbox shows a delivered confirmation request. The image does not establish whether the recipient followed the link.

![Supabase confirmation email](docs/screenshots/03-confirmation-email.png)

</details>

<details>
<summary>Invoice list, setup instructions and connected Claude tools</summary>

### 05 · Invoice list and status controls

The list shows Draft, Unpaid and Paid invoices with client, amount, due date and row actions.

![Invoice list and status controls](docs/screenshots/05-invoices.png)

### 06 · InvoiceFlow connector instructions

InvoiceFlow provides the remote MCP address, setup steps, six tool names and a sample prompt.

![InvoiceFlow connector instructions](docs/screenshots/06-connect-claude.png)

### 07 · Connected tools in Claude

Claude reports a connected InvoiceFlow server and lists all six tools.

![Connected tools in Claude](docs/screenshots/07-claude-tools.png)

</details>

<details>
<summary>PDF, manual creation, public view and Paid filter</summary>

### 10 · PDF of INV-1001

The [original PDF](docs/screenshots/INV-1001.pdf) shows ₹35,000 subtotal, ₹6,300 tax and ₹41,300 total.

![PDF of INV-1001](docs/screenshots/10-invoice-pdf.png)

### 11 · Manual entry and live preview

The separate Northwind Demo invoice DEMO-2001 includes a ₹25,000 workshop and ₹4,500 tax.

![Manual entry and live preview](docs/screenshots/11-manual-draft.png)

### 12 · Published invoice in a signed-out browser

The recipient can view DEMO-2001 and download its PDF without signing in.

![Published invoice in a signed-out browser](docs/screenshots/12-public-invoice.png)

### 13 · Search and Paid filter

Searching for DEMO-2001 with Paid selected returns the same ₹29,500 invoice.

![Search and Paid filter](docs/screenshots/13-paid-filter.png)

</details>

## Security and data privacy

- Do not commit credentials, share OAuth responses or send sensitive billing details to Claude without permission. Use synthetic data for demonstrations. The three exposed test accounts have been disabled and their passwords rotated. Use fresh reviewer identities.
- **Published records.** Anonymous users have no direct invoice or line-item access. The backend checks the public token and excludes drafts before returning JSON or a PDF. Anyone holding a valid link can see the published details, including client contact information. Previously shared links remain valid. Review older links for possible exposure before relying on their confidentiality.
- The static MCP credential is accepted when configured. Keep it unset in production. The CORS configuration also permits Vercel subdomains. Restrict origins and add per-tool write checks before broader rollout.

## Known limitations and next steps

Web amounts use ₹ even for other currencies and dashboard totals combine currencies without conversion. PDFs use the selected currency. The editor uses default payment instructions. The PDF is a single-page layout. Copying a public link republishes and changes the URL and status. Number allocation and multi-request writes can race or partially complete. There is no automatic overdue job, live push, subscription enforcement or payment reconciliation.

Priorities are persistent OAuth storage, transactional numbering and line updates, currency-aware reporting, multi-page PDFs and reminders. See [business assumptions and roadmap](ASSIGNMENT.md) for proposed plans and customer acquisition.

## Conclusion

A reviewer can trace one invoice from a conversation or manual entry to a stored draft, a published PDF and a recorded payment. The [gallery](docs/screenshots/README.md) shows the Claude draft alongside its saved invoice and PDF.
