from datetime import datetime,timedelta,timezone
from fastapi import APIRouter,Depends
from sqlalchemy import select,func
from sqlalchemy.ext.asyncio import AsyncSession
from app.auth.deps import admin_user
from app.core.db import get_db
from app.db.models import User,LedgerEntry,UsageEvent
router=APIRouter()
@router.get("/overview")
async def overview(_:User=Depends(admin_user),db:AsyncSession=Depends(get_db)):
 since=datetime.now(timezone.utc)-timedelta(days=30)
 sales=await db.scalar(select(func.coalesce(func.sum(LedgerEntry.delta),0)).where(LedgerEntry.reason=="purchase"))
 usage=await db.scalar(select(func.count()).select_from(UsageEvent).where(UsageEvent.created_at>=since))
 active=await db.scalar(select(func.count(func.distinct(UsageEvent.user_id))).where(UsageEvent.created_at>=since))
 cost=await db.scalar(select(func.coalesce(func.sum(UsageEvent.estimated_cost_usd),0)).where(UsageEvent.created_at>=since))
 users=await db.scalar(select(func.count()).select_from(User))
 return {"credits_sold":int(sales or 0),"active_users_30d":int(active or 0),"usage_events_30d":int(usage or 0),"estimated_llm_cost_usd":float(cost or 0),"registered_users":int(users or 0)}
