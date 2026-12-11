# InvoiceFlow — From Conversation to Payment

## Stack
- React + Vite + TypeScript + Tailwind
- FastAPI + FastMCP Streamable HTTP
- Supabase Auth and PostgreSQL
- ReportLab PDF generation

## Local setup

### 1. Supabase
1. Create a Supabase project.
2. Run `supabase/migration.sql` in the SQL Editor.
3. Create an Auth user through Authentication → Users or the sign-up screen.
4. Copy Project URL, anon key, and service-role key.

### 2. Backend
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
# Edit .env with Supabase values
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Windows PowerShell:
```powershell
cd backend
.\.venv\Scripts\python.exe -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Backend health: `http://localhost:8000/health`
MCP endpoint: `http://localhost:8000/mcp`

### 3. Frontend
```powershell
cd frontend
npm install
Copy-Item .env.example .env
npm run dev
```
Open `http://localhost:5173`.

### Demo invoice prompt
“Create an invoice in InvoiceFlow for ABC Technologies for website development services. Add UI design for ₹10,000, frontend development for ₹20,000, and deployment for ₹5,000. Apply 18% GST, set the due date to 15 days from today, and add a thank-you note. Save it as a draft.”

## MCP authentication
For local development, set `MCP_AUTH_TOKEN` and send `Authorization: Bearer <token>`. For production, configure `MCP_JWKS_URI`, `MCP_JWT_ISSUER`, and `MCP_JWT_AUDIENCE`. The server accepts either a valid Supabase JWT or the configured MCP static bearer token. Ownership remains scoped by the JWT `sub` claim or the configured development user for the static token.

For Claude custom connectors: open Claude Settings → Connectors, add a custom remote connector, and enter `https://invoiceflow-28ev.onrender.com/mcp`. If Claude's connector UI requests OAuth, the deployed server must be given an OAuth/DCR auth provider before direct Claude login can complete. Until that OAuth provider is configured, Claude Code or MCP Inspector can verify the server using an explicit bearer token and the reviewer JWT.

## Tests
```powershell
python -m pytest tests -q
```

## Deployment

### Supabase
1. Create project and run migration.
2. Enable email/password provider.
3. Create a reviewer account or use sign-up.

### Render backend
1. Create a Web Service from the repository.
2. Set build command `pip install -r backend/requirements.txt`.
3. Set start command `uvicorn backend.main:app --host 0.0.0.0 --port $PORT`.
4. Add the environment variables from `backend/.env.example`.
5. Verify `/health`.

### Vercel frontend
1. Import `frontend` as the project root.
2. Add `VITE_SUPABASE_URL`, `VITE_SUPABASE_ANON_KEY`, and `VITE_API_URL`.
3. Deploy. `vercel.json` provides SPA rewrites.

### Connect Claude
1. In Claude Settings → Integrations/Connectors, add a custom remote MCP connector.
2. Enter `https://[render-service]/mcp`.
3. Complete OAuth or bearer authentication.
4. Verify the six InvoiceFlow tools appear.
5. Run the demo prompt and open the resulting invoice in the dashboard.

Do not commit `.env` files or service-role keys.
