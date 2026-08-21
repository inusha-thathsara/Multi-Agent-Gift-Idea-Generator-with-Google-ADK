import os
import time
from collections import defaultdict
from typing import Dict, List, Optional

# Unset implicit GCP compute project from Cloud Run environment so GenAI SDK uses API key mode
if os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY"):
    os.environ.pop("GOOGLE_CLOUD_PROJECT", None)
    os.environ.pop("GOOGLE_CLOUD_LOCATION", None)
    os.environ["GOOGLE_GENAI_USE_VERTEXAI"] = "false"

from fastapi import FastAPI, HTTPException, Request, Depends
from fastapi.responses import HTMLResponse, JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, field_validator

from gift_advisor.runner import GiftAdvisorPipelineRunner
from gift_advisor.config import DEFAULT_MODEL, HOST, PORT

app = FastAPI(
    title="Gift Advisor - Multi-Agent Gift Recommendation System",
    description="Multi-Agent Gift Idea Generator powered by Google ADK (Agent Development Kit)",
    version="1.0.0"
)

# Ensure static directory exists
os.makedirs("static", exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")

# Rate Limiter Guardrail (Free Tier Protection)
# Limits each IP to a max of 5 requests per 60-second window
RATE_LIMIT_WINDOW_SECONDS = 60
MAX_REQUESTS_PER_WINDOW = 5
_ip_request_timestamps: Dict[str, List[float]] = defaultdict(list)

# Allowed Free-Tier / Cost-Effective Models
ALLOWED_MODELS = {
    "gemini-3.6-flash",
    "gemini-3.7-flash",
    "gemini-flash-latest",
    "gemini-3.1-flash-lite",
    "gemini-2.5-flash",
    "gemini-2.0-flash",
}



def rate_limiter(request: Request) -> None:
    """In-memory sliding window rate limiter dependency to guard against high usage."""
    client_ip = request.headers.get("x-forwarded-for", "").split(",")[0].strip() or (request.client.host if request.client else "unknown")
    now = time.time()
    timestamps = _ip_request_timestamps[client_ip]
    # Prune old timestamps outside the sliding window
    _ip_request_timestamps[client_ip] = [ts for ts in timestamps if now - ts < RATE_LIMIT_WINDOW_SECONDS]
    
    if len(_ip_request_timestamps[client_ip]) >= MAX_REQUESTS_PER_WINDOW:
        raise HTTPException(
            status_code=429,
            detail="Rate limit exceeded (max 5 requests/min). Please wait a moment before trying again to stay within free tier limits."
        )
    _ip_request_timestamps[client_ip].append(now)


class GenerateGiftRequest(BaseModel):
    recipient_input: str = Field(..., min_length=5, max_length=600, description="Description of the recipient")
    occasion: Optional[str] = Field("Birthday", max_length=60, description="Gift occasion")
    relationship: Optional[str] = Field("Friend", max_length=60, description="Relationship to recipient")
    budget_limit: float = Field(50.0, ge=1.0, le=10000.0, description="Maximum budget limit")
    currency: Optional[str] = Field("USD", max_length=10, description="Currency symbol or abbreviation")
    model_name: Optional[str] = Field(DEFAULT_MODEL, description="Gemini model name")

    @field_validator("model_name")
    @classmethod
    def validate_model_name(cls, v: Optional[str]) -> str:
        model = v or DEFAULT_MODEL
        if model not in ALLOWED_MODELS:
            return DEFAULT_MODEL
        return model


@app.get("/healthz")
async def health_check():
    """Lightweight health check endpoint for Cloud Run uptime checks."""
    return {"status": "ok", "service": "gift-advisor"}


@app.get("/favicon.ico", include_in_schema=False)
async def get_favicon():
    """Serve the SVG favicon directly for browser /favicon.ico requests."""
    return FileResponse("static/favicon.svg", media_type="image/svg+xml")


@app.get("/", response_class=HTMLResponse)
async def get_index():
    with open("static/index.html", "r", encoding="utf-8") as f:
        return f.read()


@app.post("/api/generate", dependencies=[Depends(rate_limiter)])
async def generate_gift_ideas(payload: GenerateGiftRequest):


    try:
        runner = GiftAdvisorPipelineRunner(model_name=payload.model_name or DEFAULT_MODEL)
        result = await runner.run(
            recipient_input=payload.recipient_input,
            occasion=payload.occasion or "Birthday",
            relationship=payload.relationship or "Friend",
            budget_limit=payload.budget_limit,
            currency=payload.currency or "USD",
        )

        return JSONResponse(
            content={
                "success": True,
                "session_id": result.session_id,
                "recipient_input": result.recipient_input,
                "occasion": result.occasion,
                "relationship": result.relationship,
                "budget_limit": result.budget_limit,
                "currency": result.currency,
                "steps": {
                    "profile_analyzer": {
                        "name": "Profile Analyzer Agent",
                        "title": "Persona & Context Extraction",
                        "output": result.recipient_profile,
                    },
                    "idea_finder": {
                        "name": "Idea Finder Agent",
                        "title": "Creative Gift Ideation",
                        "output": result.candidate_gift_ideas,
                    },
                    "budget_filter": {
                        "name": "Budget Filter Agent",
                        "title": "Budget Audit & Ranked Curation",
                        "output": result.final_gift_recommendations,
                    }
                }
            }
        )
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("web_app:app", host=HOST, port=PORT, reload=True)

