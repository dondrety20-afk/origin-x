from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.auth.api import router as auth
from app.narrative.api import router as narrative
from app.scholarly.api import router as scholarly
from app.billing.api import router as billing
from app.analytics.api import router as analytics
app=FastAPI(title="OriginX API",version="2.0.0")
app.add_middleware(CORSMiddleware,allow_origins=[x.strip() for x in settings.cors_origins.split(",")],allow_credentials=True,allow_methods=["*"],allow_headers=["*"])
app.include_router(auth,prefix="/auth",tags=["auth"]);app.include_router(narrative,prefix="/narrative",tags=["narrative"]);app.include_router(scholarly,prefix="/scholarly",tags=["scholarly"]);app.include_router(billing,prefix="/billing",tags=["billing"]);app.include_router(analytics,prefix="/analytics",tags=["analytics"])
@app.get("/health")
async def health(): return {"status":"ok"}
