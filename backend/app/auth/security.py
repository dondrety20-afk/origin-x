from datetime import datetime,timedelta,timezone
import jwt
from pwdlib import PasswordHash
from app.core.config import settings
password_hash=PasswordHash.recommended()
def hash_password(p:str)->str:return password_hash.hash(p)
def verify_password(p:str,h:str)->bool:return password_hash.verify(p,h)
def issue_token(uid:str)->str:
 now=datetime.now(timezone.utc)
 return jwt.encode({"sub":uid,"iat":now,"exp":now+timedelta(minutes=settings.jwt_expire_minutes)},settings.jwt_secret,algorithm="HS256")
def decode_token(t:str)->str:return jwt.decode(t,settings.jwt_secret,algorithms=["HS256"])["sub"]
