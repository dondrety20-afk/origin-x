import stripe
from fastapi import APIRouter,Depends,HTTPException,Request
from pydantic import BaseModel,Field
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select,func
from app.core.config import settings
from app.core.db import get_db
from app.auth.deps import current_user
from app.db.models import User,LedgerEntry
router=APIRouter()
class Checkout(BaseModel): credits:int=Field(ge=100,le=10000)
@router.post("/stripe/checkout")
async def checkout(req:Checkout,user:User=Depends(current_user)):
 if not settings.stripe_secret_key: raise HTTPException(503,"Stripe not configured")
 stripe.api_key=settings.stripe_secret_key
 s=stripe.checkout.Session.create(mode="payment",success_url=settings.stripe_success_url,cancel_url=settings.stripe_cancel_url,client_reference_id=str(user.id),metadata={"user_id":str(user.id),"credits":str(req.credits)},line_items=[{"quantity":1,"price_data":{"currency":"usd","unit_amount":req.credits,"product_data":{"name":f"OriginX {req.credits} credits"}}}])
 return {"checkout_url":s.url}
@router.post("/stripe/webhook")
async def webhook(request:Request,db:AsyncSession=Depends(get_db)):
 if not settings.stripe_webhook_secret: raise HTTPException(503,"Stripe webhook not configured")
 try: event=stripe.Webhook.construct_event(await request.body(),request.headers.get("stripe-signature"),settings.stripe_webhook_secret)
 except Exception: raise HTTPException(400,"Invalid webhook signature")
 if event["type"]=="checkout.session.completed":
  obj=event["data"]["object"];meta=obj.get("metadata",{});uid=meta.get("user_id");credits=int(meta.get("credits","0"));ref="stripe:"+obj["id"]
  if not uid or credits<=0: raise HTTPException(400,"Invalid checkout metadata")
  if not await db.scalar(select(LedgerEntry).where(LedgerEntry.provider_ref==ref)):
   db.add(LedgerEntry(user_id=uid,delta=credits,reason="purchase",provider_ref=ref));await db.commit()
 return {"received":True}
@router.get("/credits")
async def credits(user:User=Depends(current_user),db:AsyncSession=Depends(get_db)):
 n=await db.scalar(select(func.coalesce(func.sum(LedgerEntry.delta),0)).where(LedgerEntry.user_id==user.id))
 return {"credits":int(n or 0)}
