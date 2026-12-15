# TrustAI 360

### Responsible AI. Transparent Decisions.

**TrustAI 360** is a multilingual AI Safety and Governance Platform designed to support responsible, transparent, and secure AI systems.

It helps organizations evaluate AI inputs, monitor risks, manage security incidents, enforce governance policies, and track compliance activities.

## Live Application

- **Frontend:** [TrustAI 360](https://trust-ai-360.vercel.app/)
- **Backend API:** [TrustAI 360 API](https://trustai360.onrender.com/)
- **API Documentation:** [Swagger UI](https://trustai360.onrender.com/docs)
- **GitHub Repository:** [TrustAI360](https://github.com/Gopal-Kale/TrustAI360)

## Key Features

- **AI Evaluation:** Evaluate AI inputs using rule-based checks and Google Gemini AI.
- **Risk Monitoring:** Monitor security events and potential risks.
- **Security Alerts:** Identify and manage security-related alerts.
- **Incident Management:** Create, assign, track, and resolve incidents.
- **AI Governance:** Create and manage governance policies.
- **Compliance Rules:** Manage compliance rules and severity levels.
- **Compliance Evaluation:** Evaluate AI inputs against active compliance rules.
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

## Project Architecture

```text
TrustAI360/
│
├── backend/
│   ├── engine/
│   ├── main.py
│   ├── database.py
│   ├── requirements.txt
│   └── .env.example
│
├── frontend/
│   ├── public/
│   ├── src/
│   ├── package.json
│   └── .env.example
│
├── .gitignore
├── README.md
└── render.yaml
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/Gopal-Kale/TrustAI360.git
cd TrustAI360
```

### 2. Backend Setup

Open a terminal:

```bash
cd backend
python -m venv .venv
```

Activate the virtual environment on Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create the environment file:

```powershell
Copy-Item .env.example .env
```

Configure the required environment variables in `backend/.env`:

```env
SUPABASE_URL=your_supabase_project_url
SUPABASE_KEY=your_backend_supabase_key
SUPABASE_PUBLISHABLE_KEY=your_supabase_publishable_key
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=your_gemini_model
```

Start the backend server:

```bash
uvicorn main:app --reload
```

Backend URL: http://localhost:8000

API Documentation: http://localhost:8000/docs

### 3. Frontend Setup

Open another terminal:

```bash
cd frontend
npm install
```

Create the frontend environment file:

```powershell
Copy-Item .env.example .env
```

Configure `frontend/.env`:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000
VITE_SUPABASE_URL=your_supabase_project_url
VITE_SUPABASE_PUBLISHABLE_KEY=your_supabase_publishable_key
```

Start the frontend:

```bash
npm run dev
```

Frontend URL: http://localhost:5173

## Deployment Architecture

TrustAI 360 uses the following deployment architecture:

| Component | Platform |
|---|---|
| Frontend | Vercel |
| Backend | Render |
| Database | Supabase PostgreSQL |
| Authentication | Supabase Auth |
| AI Integration | Google Gemini |

Production environment variables, CORS configuration, authentication, and database security should be maintained through the respective hosting provider settings.

## Security Notes

- Never commit `.env` files to GitHub.
- Never expose Supabase secret or service-role keys in frontend code.
- Never expose Gemini API keys in frontend code.
- Store sensitive credentials securely in backend environment variables.
- Enable and maintain appropriate Supabase Row Level Security policies.
- Validate and authenticate API requests.

## Developer

**Gopal B. Kale**

Computer Science and Engineering Student

GitHub: [Gopal-Kale](https://github.com/Gopal-Kale)

Project Repository: [TrustAI360](https://github.com/Gopal-Kale/TrustAI360)

## Project Status

**Deployed – Actively Under Development**

TrustAI 360 is deployed with its frontend and backend services. Development, testing, feature improvements, and production readiness activities are ongoing.
