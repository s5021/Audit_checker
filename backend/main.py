from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import checklist, analyze, compare

app = FastAPI(
    title="Internal Audit Checker API",
    description="Azure-powered document compliance verification",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://app-audit-frontend.azurewebsites.net",
        "http://localhost:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(checklist.router)
app.include_router(analyze.router)
app.include_router(compare.router)

@app.get("/health")
def health_check():
    return {"status": "ok", "service": "audit-checker-backend"}