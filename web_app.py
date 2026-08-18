import os
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from typing import Optional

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

class GenerateGiftRequest(BaseModel):
    recipient_input: str = Field(..., description="Description of the recipient")
    occasion: Optional[str] = Field("Birthday", description="Gift occasion")
    relationship: Optional[str] = Field("Friend", description="Relationship to recipient")
    budget_limit: float = Field(50.0, ge=1.0, description="Maximum budget limit")
    currency: Optional[str] = Field("USD", description="Currency symbol or abbreviation")
    model_name: Optional[str] = Field(DEFAULT_MODEL, description="Gemini model name")


@app.get("/", response_class=HTMLResponse)
async def get_index():
    with open("static/index.html", "r", encoding="utf-8") as f:
        return f.read()


@app.post("/api/generate")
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
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("web_app:app", host=HOST, port=PORT, reload=True)
