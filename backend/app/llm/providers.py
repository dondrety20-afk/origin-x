from openai import AsyncOpenAI
from fastapi import HTTPException
from app.core.config import settings
def grok_client():
 if not settings.grok_api_key: raise HTTPException(503,"Grok API key is not configured")
 return AsyncOpenAI(api_key=settings.grok_api_key,base_url=settings.grok_base_url)
def openai_client():
 if not settings.openai_api_key: raise HTTPException(503,"OpenAI API key is not configured")
 return AsyncOpenAI(api_key=settings.openai_api_key)
