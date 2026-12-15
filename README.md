# TrustAI 360

### Responsible AI. Transparent Decisions.

TrustAI 360 is a multilingual AI Safety and Governance Platform designed to support responsible, transparent, and secure AI systems.

The platform provides AI evaluation, risk monitoring, security alerts, incident management, governance policies, compliance tracking, and audit logging.

## Key Features

- **AI Evaluation:** Evaluate AI inputs using rule-based checks and Google Gemini AI integration.
- **Risk Monitoring:** Monitor security events and potential risks.
- **Security Alerts:** Identify and manage security-related alerts.
- **Incident Management:** Create, assign, track, and resolve incidents.
- **AI Governance:** Manage governance policies and compliance rules.
- **Compliance Evaluation:** Evaluate AI-related compliance requirements.
- **Reports and Exports:** Generate compliance reports in PDF and CSV formats.
- **Audit Logs:** Maintain records of important system activities.
- **Multilingual Interface:** English, Hindi, and Marathi support.
- **Authentication:** Supabase-based user authentication.
- **Database Security:** Supabase PostgreSQL with Row Level Security (RLS).

## Technology Stack

### Frontend
- React 19
- Vite
- JavaScript
- CSS
- Supabase JavaScript Client
- i18next
- react-i18next

### Backend
- Python
- FastAPI
- Uvicorn
- Pydantic
- Python-dotenv
- Supabase Python SDK

### Database and AI Services
- Supabase Authentication
- Supabase PostgreSQL
- Supabase Row Level Security
- Google Gemini AI

## Project Structure

```text
TrustAI360/
|
|-- backend/
|   |-- engine/
|   |-- main.py
|   |-- database.py
|   |-- requirements.txt
|   |-- .env.example
|   |-- tests...
|
|-- frontend/
|   |-- public/
|   |-- src/
|   |-- package.json
|   |-- .env.example
|
|-- .gitignore
|-- README.md
|-- render.yaml
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/Gopal-Kale/TrustAI360.git
cd TrustAI360
```

### 2. Backend Setup

Open a terminal:

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Create your backend environment file:

```powershell
Copy-Item .env.example .env
```

Configure the following variables in `backend/.env`:

```env
SUPABASE_URL=your_supabase_project_url
SUPABASE_KEY=your_backend_supabase_key
SUPABASE_PUBLISHABLE_KEY=your_supabase_publishable_key
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=your_gemini_model
CORS_ORIGINS=http://localhost:5173
```

Start the backend server:

```powershell
uvicorn main:app --reload
```

Backend URL:

http://localhost:8000

API Documentation:

http://localhost:8000/docs

### 3. Frontend Setup

Open another terminal from the project root:

```powershell
cd frontend
npm install
```

Create the frontend environment file:

```powershell
Copy-Item .env.example .env
```

Configure the following variables in `frontend/.env`:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000
VITE_SUPABASE_URL=your_supabase_project_url
VITE_SUPABASE_PUBLISHABLE_KEY=your_supabase_publishable_key
```

Start the frontend:

```powershell
npm run dev
```

Frontend URL:

http://localhost:5173

## Security Notes

- Never commit `.env` files to GitHub.
- Never expose Supabase secret or service-role keys in frontend code.
- Never expose Gemini API keys in frontend code.
- Keep backend secrets in the backend environment or hosting provider's secure environment-variable settings.
- Enable and maintain appropriate Supabase Row Level Security policies.

## Deployment

Deployment configuration is in progress.

The planned production architecture includes:

- Frontend hosting: Vercel
- Backend hosting: Render or another suitable Python hosting provider
- Database and Authentication: Supabase
- AI integration: Google Gemini

Production environment variables, CORS configuration, authentication, and database security must be verified before public deployment.

## Developer

**Gopal B. Kale**

GitHub: https://github.com/Gopal-Kale

Project Repository: https://github.com/Gopal-Kale/TrustAI360

## Project Status

**Under Development**

The platform is actively being developed, tested, documented, and prepared for production deployment.
