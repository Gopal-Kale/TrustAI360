
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="TrustAI 360 API",
    description="Multilingual AI Safety and Governance Platform",
    version="1.0.0"
)

# Allow our React frontend to communicate with FastAPI
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def home():
    return {
        "message": "Welcome to TrustAI 360 API",
        "status": "running"
    }


@app.get("/api/health")
def health_check():
    return {
        "project": "TrustAI 360",
        "status": "healthy",
        "message": "Backend connected successfully!",
        "supported_languages": [
            "English",
            "Hindi",
            "Marathi"
        ]
    }
