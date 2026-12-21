from fastapi import Depends,HTTPException
from fastapi.security import HTTPBearer,HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.db import get_db
from app.db.models import User
from app.auth.security import decode_token
bearer=HTTPBearer()
async def current_user(c:HTTPAuthorizationCredentials=Depends(bearer),db:AsyncSession=Depends(get_db)):
 try: uid=decode_token(c.credentials)
 except Exception: raise HTTPException(401,"Invalid or expired token")
 user=await db.scalar(select(User).where(User.id==uid))
 if not user: raise HTTPException(401,"User not found")
 return user
async def admin_user(user:User=Depends(current_user)):
 if not user.is_admin: raise HTTPException(403,"Admin access required")
 return user
