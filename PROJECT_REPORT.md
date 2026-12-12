# InvoiceFlow | Project report

**Assessment date** 12 December 2026 · **Application baseline** [50fa69b](https://github.com/BorraPoojitha/invoiceflow/commit/50fa69ba9f949e556407d56a0d6b02d42bdf4650)

## Abstract

InvoiceFlow turns service descriptions into stored invoices through a browser or six authenticated Claude tools. Both entry points share validation, decimal calculations and persistence. A worked example produces ₹41,300 from ₹35,000 of work and 18% tax. Automated tests and prior live protocol checks support the core workflow. The security review retired the exposed test accounts and verified the new database policies. The [visual walkthrough](#visual-walkthrough) includes the delivered confirmation email, the connected Claude interface and the saved draft.

## Introduction and problem statement

A consultant agrees on deliverables in a conversation, bills a client later and needs to know what was paid. Each handoff creates opportunities for inconsistent amounts and stale documents. Small agencies need a record that survives a chat session and can be corrected before publication.

### Existing workflow and limitations

| Typical practice | Failure mode | Proposed system response |
|---|---|---|
| Copy a chat summary into a spreadsheet | Missing items or stale formulas | Structured line items and server recalculation |
| Email successive PDF attachments | Recipient sees an outdated attachment | A shared view reads the current stored data |
| Track payment in a separate note | Dashboard diverges from reality | Explicit owner action records Paid |
| Ask an assistant for a formatted invoice | No durable application record from text alone | A tool returns a stored ID that works across interfaces |

These are workflow assumptions from the project brief. No user study or measured time savings are claimed.

## Requirements and acceptance criteria

| ID | Functional requirement | Observable result |
|---|---|---|
| F1 | Register, confirm email when configured, sign in and sign out | Supabase session permits private routes |
| F2 | Manage multiple clients and invoices | Create, view, edit, duplicate, search, filter and delete |
| F3 | Calculate and preview | Lines, discount and tax produce a reproducible total |
| F4 | Distribute invoices | Private PDF, published page and public PDF work |
| F5 | Track payment | Paid row is reflected after dashboard refresh |
| F6 | Support natural language | Claude can invoke six tools on the same owner data |

| Non-functional target | Design response | Boundary |
|---|---|---|
| Confidentiality | Session validation, owner filters, RLS, HTTPS | Public links are bearer capabilities |
| Integrity | Pydantic, Decimal, uniqueness constraints | Writes span several PostgREST calls |
| Portability | Python 3.12 container, pinned backend requirements, npm lockfiles, embedded fonts | Hosted Supabase required for integration |
| Reliability | Health endpoint and repeatable tests | No load, failover or uptime evidence |
| Usability | Preview and consistent identifiers across clients | Refresh required, limited currency display |

## System architecture

```mermaid
flowchart TB
  subgraph Clients
    A[Owner browser]
    B[Claude]
    C[Recipient browser]
  end
  subgraph Render
    R[Private REST routes]
    O[OAuth provider]
    M[FastMCP tools]
    P[Published API]
    S[InvoiceService]
    D[PDF renderer]
  end
  A -->|Supabase session| R
  B -->|PKCE| O
  O -->|Access grant| B
  B -->|Bearer| M
  C -->|Token from URL| P
  R --> S
  M --> S
  P --> S
  R --> D
  P --> D
  R --> Auth[Supabase Auth]
  S -->|Privileged PostgREST calls| DB[(Postgres)]
```

Vercel serves the browser application. Render mounts the stateless MCP transport within FastAPI and manages its lifespan. A stateless request transport still depends on the provider's in-memory grants. Both REST and MCP instantiate the same service class and use the same database.

## Database design

```mermaid
erDiagram
  AUTH_USERS ||--o| PROFILES : identifies
  AUTH_USERS ||--o{ BUSINESS_PROFILES : owns
  AUTH_USERS ||--o{ CLIENTS : owns
  AUTH_USERS ||--o{ INVOICES : owns
  CLIENTS o|--o{ INVOICES : billed
  INVOICES ||--o{ INVOICE_LINE_ITEMS : contains
  INVOICES {
    uuid id PK
    uuid user_id FK
    uuid client_id FK
    text invoice_number
    text status
    numeric total_amount
    text public_token UK
  }
  INVOICE_LINE_ITEMS {
    uuid id PK
    uuid invoice_id FK
    numeric quantity
    numeric unit_price
    numeric line_total
    integer sort_order
  }
```

The migration enables pgcrypto and creates UUID keys. An insert trigger on `auth.users` seeds profiles. The schema permits multiple business profiles even though the trigger creates one. Invoice numbers are unique within an owner. Prices and totals use numeric(14,2), quantity numeric(12,3) and tax percent numeric(7,3). The schema can represent zero lines, while the input model requires at least one.

Policies restrict private rows by `auth.uid()` and check line ownership through the parent. The API's service role bypasses these policies, making explicit owner filters essential. The [live hardening migration](supabase/secure_published_invoices.sql) removed the public SELECT policies and revoked anonymous invoice and line privileges. Authenticated queries remain owner-scoped irrespective of publication status. Browser roles also lost table-wide TRUNCATE rights across all five application tables. The migration checks its assumptions before commit. The [verification query](supabase/verify_invoice_access.sql) inspects privileges without reading invoice contents.

The previous policies allowed direct access to published rows, including their tokens. The migration preserves existing links and cannot determine whether someone previously copied them. Review sensitive legacy links separately. Republishing changes both the link and payment status.

## Modules and implementation details

| Source | Responsibility and behavior |
|---|---|
| [Browser](frontend/src/App.clean.tsx) | Login uses Supabase JS. Dashboard reads summary data. Lists search locally and request status filtering from the server. Editor holds numeric drafts as strings, skips undescribed lines on save and sends numeric JSON. |
| [REST](backend/main.py) and [auth](backend/auth.py) | Validate a Supabase bearer via the user endpoint, apply route dependencies and map missing records to 404. Public PDF and JSON use token lookup. |
| [Models](backend/models.py) | Define client and line constraints. A three-character currency is accepted. Due date ordering and client email syntax are not enforced by this model. |
| [Invoice service](backend/invoice_service.py) | Reuses clients by owner and exact name. A matching name does not update the stored email. Creates header followed by lines. Update checks ownership, patches the header and replaces lines. |
| [MCP server](backend/mcp_server.py) | Registers tools, handles grants and resolves the verified subject. See the [tool contracts](README.md#tool-contracts). |
| [PDF](backend/pdf.py) | Renders A4 on demand from saved values. Sorts by line order, limits descriptions to 55 characters and defaults the business label to My Business. There is no PDF storage tier. |

### Invoice lifecycle and synchronization

```mermaid
stateDiagram-v2
  [*] --> Draft : Create or duplicate
  Draft --> Unpaid : Publish
  Unpaid --> Paid : Record payment
  Draft --> Paid : Direct paid action allowed
  Paid --> Unpaid : Publish again
  Unpaid --> Unpaid : Rotate link
```

This diagram shows common service actions. Overdue is an allowed database value and list filter, with no scheduled transition. A Paid record created directly from a draft has no public link until publication. Editing a published invoice changes what its recipient sees. Publishing again generates a new token and invalidates the previous link. The list's copy-link action also publishes. Fetch the list again after changes made through Claude. There is no background synchronization channel.

### Numbering and calculation logic

The service reads the owner's latest invoice by creation time, increments the final hyphen-separated numeric segment and prefixes `INV-`. Empty history or an unparsable suffix falls back to 1001. Concurrent requests can select the same number. The unique constraint can reject one request. An explicit number overrides generation.

```text
subtotal = sum(quantity × unit_price)
taxable  = max(subtotal − discount_amount, 0)
tax      = taxable × tax_percent / 100
total    = taxable + tax
```

The service converts inputs through decimal strings. It rounds each returned amount to cents with ROUND_HALF_UP after computing the unrounded expressions. Line totals round independently, so a sum of displayed lines can differ by a cent. A discount above subtotal leaves a zero taxable base. The browser uses JavaScript numbers for preview. Saved results are authoritative.

| Example | Subtotal | Discount | Tax | Total |
|---|---:|---:|---:|---:|
| 10000 + 20000 + 5000 at 18% | 35000.00 | 0.00 | 6300.00 | 41300.00 |
| 2.5 × 100.25 at 12.5% | 250.63 | 50.00 | 25.08 | 225.70 |
| First example after a 1000 discount | 35000.00 | 1000.00 | 6120.00 | 40120.00 |

## MCP and OAuth integration

```mermaid
sequenceDiagram
  participant C as Claude
  participant P as OAuth provider
  participant W as Website
  participant A as Supabase Auth
  participant T as MCP tool
  C->>P: Register and authorize with S256 challenge
  P-->>W: Redirect to login with state
  W->>A: Sign in or resume session
  A-->>W: User session
  W->>P: Complete state with Supabase bearer
  P->>A: Resolve authenticated UUID
  P-->>W: Registered redirect with one-use code
  W-->>C: Follow callback
  C->>P: Code and verifier
  P-->>C: Opaque access and refresh tokens
  C->>T: Tool arguments and access token
  T->>P: Validate access grant
  P-->>T: Verified subject and scopes
  T-->>C: Owner-scoped result
```

Claude handles language interpretation externally. InvoiceFlow does not call an inference API. The provider binds each code and refresh grant to a user. A client ID identifies the integration, which can serve many users. Looking up an owner by that client ID would mix users. The current provider preserves the subject on refresh, rejects replay and uses FastMCP's claims-aware access token. No raw token parsing is needed inside a tool. The configured read scope is shared by all handlers. Separate write enforcement and durable grant storage remain future work.

## Visual walkthrough

[View all 13 images](docs/screenshots/README.md) · [Download INV-1001 (PDF)](docs/screenshots/INV-1001.pdf)

<details>
<summary>Figures 01–05 · Account access, dashboard and invoice management</summary>

### 01 · Landing page

The public site introduces invoice creation by conversation and previews the ABC Technologies example.

![Landing page](docs/screenshots/01-landing.png)

### 02 · Sign-in and account recovery

Returning users can sign in or request a password reset. New users can register from the same page.

![Sign-in and account recovery](docs/screenshots/02-sign-in.png)

### 03 · Supabase confirmation email

The inbox shows a delivered confirmation request. The image does not establish whether the recipient followed the link.

![Supabase confirmation email](docs/screenshots/03-confirmation-email.png)

### 04 · Dashboard with 16 invoices

The dashboard reconciles ₹10,67,310 invoiced against ₹3,56,950 paid and ₹7,10,360 outstanding.

![Dashboard with 16 invoices](docs/screenshots/04-dashboard.png)

### 05 · Invoice list and status controls

The list shows Draft, Unpaid and Paid invoices with client, amount, due date and row actions.

![Invoice list and status controls](docs/screenshots/05-invoices.png)

</details>

### Claude and the saved invoice

The project owner captured the connector and a successful draft creation in Claude. The connected tool list establishes discovery. The conversation documents one operation, **create_invoice**. The separate protocol tests cover all six operations.

![Connected tools in Claude](docs/screenshots/07-claude-tools.png)

![Claude creates INV-1001](docs/screenshots/08-claude-draft.png)

The website and downloaded document match the conversation on the client, number and dates. INV-1001 was issued on 12 December 2026 and due on 27 December 2026. The three prices add to ₹35,000. With zero discount, 18% tax adds ₹6,300. The reviewer guide introduces a discount in a later exercise.

![INV-1001 in the web editor](docs/screenshots/09-editor.png)

<details>
<summary>Figure 06 · Connector setup in InvoiceFlow</summary>

### 06 · InvoiceFlow connector instructions

InvoiceFlow provides the remote MCP address, setup steps, six tool names and a sample prompt.

![InvoiceFlow connector instructions](docs/screenshots/06-connect-claude.png)

</details>

<details>
<summary>Figure 10 · Original invoice PDF preview</summary>

### 10 · PDF of INV-1001

The [original PDF](docs/screenshots/INV-1001.pdf) shows ₹35,000 subtotal, ₹6,300 tax and ₹41,300 total.

![PDF of INV-1001](docs/screenshots/10-invoice-pdf.png)

</details>

### Publication and payment

A separate live browser run used DEMO-2001. The signed-out view preserved the ₹29,500 total. After recording payment, the same invoice appeared under Paid.

<details>
<summary>Figures 11–13 · Manual creation, recipient view and recorded payment</summary>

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

## Testing methodology

Run pytest only under `tests/`. Calculation tests use known results. PDF tests inspect embedded fonts and character mappings. The HTTP integration test mounts FastAPI with a substituted login dependency and invoice service, performs real authorization-code exchanges, then invokes tools for two owners through the same client. It checks identity propagation independently of Supabase availability. Live checks from the preceding implementation work complement these tests.

## Verification record

| Case | Result | Evidence and limits |
|---|---|---|
| Decimal totals and discount | Passed this audit | Two cases in [test_invoice_service.py](tests/test_invoice_service.py) |
| PDF currencies | Passed this audit | Four cases in [test_pdf.py](tests/test_pdf.py) |
| Six tools, two identities and refresh replay | Passed this audit | One [HTTP integration test](tests/test_mcp_identity.py), substituted storage and login |
| Setup checks | Passed this audit | Both npm clean-install dry runs and the Python requirements dry run succeeded. FastAPI imported from the documented backend working directory. No fresh install was performed |
| Frontend compilation | Passed this audit | Root Vite build and frontend TypeScript plus Vite build using installed dependencies |
| Deployment availability | Passed this audit | Vercel root, Render health, docs, OpenAPI, OAuth server and resource metadata returned 200. Both database flags true. Anonymous MCP returned 401 |
| Live OAuth with shared client | Passed in prior run at [7908286](https://github.com/BorraPoojitha/invoiceflow/commit/7908286) | Two temporary Supabase accounts, PKCE, refresh rotation and all six tools, including cross-user rejection. HTTP client, no Claude UI |
| Browser numeric editing | Passed in prior run at [ea9c4e8](https://github.com/BorraPoojitha/invoiceflow/commit/ea9c4e8) | Chrome against deployed assets with intercepted API responses. Verified clearing, decimals, totals, creation and update payloads |
| Live PDF rendering | Passed in prior run at 50fa69b | Private downloads for four currencies and public INR PDF. Six symbols per sample and both font weights verified |
| Credential retirement | Verified live | Three enabled accounts associated with the old reviewer instructions and two test utilities were disabled. Passwords were replaced and discarded. Zero remaining Supabase session rows for those users. No accounts or invoices were removed during rotation |
| Fresh signup and confirmation | Passed via generated signup link | Supabase generated a signup link for a temporary account. Verification set the confirmation timestamp and browser password login succeeded. No mailbox delivery or browser signup form was tested |
| Production browser | Passed in headless Chrome | Live Vercel UI and Render API, no request mocks. Created a ₹29,500 invoice, edited quantity to two, downloaded a PDF, published, opened the guest view and marked Paid. Search by client and number and Draft/Paid filters passed. Dashboard showed one invoice, ₹59,000 invoiced and paid, zero outstanding |
| Direct Supabase isolation | Passed live | Two fresh identities tested in both directions. Owner reads succeeded. Anonymous invoice and line reads returned 401. The other user saw empty arrays for drafts and published records. Cross-user and anonymous update and delete attempts affected no rows |
| REST and sharing | Passed live | Foreign invoice details, private PDF, replacement, publication, payment and deletion returned 404. Valid public JSON and PDF worked after migration. Invalid links returned 404 |
| OAuth and MCP | Passed live | Same registered client, two PKCE exchanges, refresh rotation and replay rejection. Each account invoked all six tools. Private reads and mutations remained scoped to the correct user |
| Confirmation email | Owner-supplied screenshot | [Inbox capture](docs/screenshots/03-confirmation-email.png) shows receipt. A separate live signup returned 200, but the test alias confirmation timed out. |
| Claude application | Owner-supplied screenshots | [Connected tools](docs/screenshots/07-claude-tools.png), [creation result](docs/screenshots/08-claude-draft.png) and [matching editor](docs/screenshots/09-editor.png). The other five operations were tested through the protocol. |
| Infrastructure | Pending | No new-project provisioning or load test |

The live verification removed only the temporary accounts it created and their associated test rows. The credential review used account status and administrative rotation without replaying published passwords. The project did not require changing any deployment keys. Historical commits were retained.

Seven pytest cases passed with three warnings. The checks establish behavior in the stated contexts. A healthy endpoint alone cannot establish tool authorization or successful email delivery.

## Challenges and solutions

| Challenge | Implemented response |
|---|---|
| Base token model lost the user's subject | Use the FastMCP model and request dependency, validate UUID and bind refresh grants per user |
| A cleared field immediately became zero | Preserve editable strings until calculation and submission |
| Static creation route supplied no ID | Route `new` through the shared invoice ID parameter |
| Rupee glyph rendered as a square | Bundle and embed Lato regular and bold and test each currency |

## Deployment and operations

Use the [setup procedure](README.md#local-installation). Apply the SQL migration before signup, deploy the root Dockerfile on Render, then publish the root Vite build on Vercel. Align browser API origin, public application URL, CORS, OAuth issuer and Supabase redirects. Test health, metadata, registration and one private draft before a demonstration. A Render restart clears process-local grants and may require reconnection.

## Outcomes and commercial context

The repository implements a shared workflow for drafting, editing, publishing, downloading and tracking invoices. Its differentiator is the stored, owner-scoped invoice behind a conversation. The [business brief](ASSIGNMENT.md) targets freelancers and small teams. At 25 invoices and 100 PDF views per month it estimates ₹10–₹45 per active customer. This is a planning assumption, excluding the customer's Claude subscription. The proposed Free, ₹499 Pro and ₹1,499 Business plans are marketing concepts. Billing and limits are absent. Community outreach, partner demonstrations and early-user trials are proposed acquisition channels.

## Future scope and conclusion

First address tool-specific write scopes, atomic persistence and durable OAuth sessions. Next add multi-page PDFs, currency-aware reporting, overdue reminders and editable business profiles. Longer-term opportunities include team approvals, reconciliation and regional tax templates. The MVP demonstrates a functioning shared service. The submitted captures document invoice creation in Claude. The video script covers the remaining presentation steps.

## References

- [Project brief and roadmap](ASSIGNMENT.md), [SQL migration](supabase/migration.sql), [backend dependencies](backend/requirements.txt), [frontend package](frontend/package.json).
- [Render configuration](render.yaml), [container image](Dockerfile), [Vercel configuration](vercel.json), [Lato license](backend/fonts/OFL.txt).
- [Reviewer procedure](REVIEWER_GUIDE.md), [recording plan](DEMO_SCRIPT.md), [screenshot gallery](docs/screenshots/README.md).
