import base64,os
from fastapi import APIRouter,Depends,HTTPException
from pydantic import BaseModel,EmailStr,Field
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from solders.pubkey import Pubkey
from nacl.signing import VerifyKey
from app.core.db import get_db
from app.core.redis import redis
from app.db.models import User
from app.auth.security import hash_password,verify_password,issue_token
from app.auth.deps import current_user
router=APIRouter()
class Register(BaseModel): email:EmailStr;password:str=Field(min_length=12,max_length=128)
class Login(BaseModel): email:EmailStr;password:str
class Wallet(BaseModel): wallet:str
class WalletProof(BaseModel): wallet:str;nonce:str;signature:str
@router.post("/register")
async def register(req:Register,db:AsyncSession=Depends(get_db)):
 if await db.scalar(select(User).where(User.email==req.email)): raise HTTPException(409,"Email exists")
 u=User(email=req.email,password_hash=hash_password(req.password));db.add(u);await db.commit();await db.refresh(u)
 return {"access_token":issue_token(str(u.id)),"token_type":"bearer"}
@router.post("/login")
async def login(req:Login,db:AsyncSession=Depends(get_db)):
 u=await db.scalar(select(User).where(User.email==req.email))
 if not u or not u.password_hash or not verify_password(req.password,u.password_hash): raise HTTPException(401,"Invalid credentials")
 return {"access_token":issue_token(str(u.id)),"token_type":"bearer"}
@router.post("/wallet/challenge")
async def challenge(req:Wallet):
 try: Pubkey.from_string(req.wallet)
 except Exception: raise HTTPException(422,"Invalid wallet")
 nonce=base64.urlsafe_b64encode(os.urandom(24)).decode().rstrip("=")
 await redis.setex("wallet-nonce:"+req.wallet,300,nonce)
 return {"nonce":nonce,"message":f"Sign in to OriginX. Wallet: {req.wallet}. Nonce: {nonce}. Expires in 5 minutes."}
@router.post("/wallet/verify")
async def wallet_verify(req:WalletProof,db:AsyncSession=Depends(get_db)):
 expected=await redis.getdel("wallet-nonce:"+req.wallet)
 if not expected or expected!=req.nonce: raise HTTPException(401,"Challenge expired")
 message=f"Sign in to OriginX. Wallet: {req.wallet}. Nonce: {req.nonce}. Expires in 5 minutes."
 try: VerifyKey(bytes(Pubkey.from_string(req.wallet))).verify(message.encode(),base64.b64decode(req.signature))
 except Exception: raise HTTPException(401,"Invalid wallet signature")
 u=await db.scalar(select(User).where(User.wallet_address==req.wallet))
 if not u: u=User(wallet_address=req.wallet);db.add(u);await db.commit();await db.refresh(u)
 return {"access_token":issue_token(str(u.id)),"token_type":"bearer"}
@router.get("/me")
async def me(user:User=Depends(current_user)): return {"id":str(user.id),"email":user.email,"wallet":user.wallet_address,"is_admin":user.is_admin}
