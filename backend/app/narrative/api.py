import uuid
from fastapi import APIRouter,Depends,WebSocket,WebSocketDisconnect,HTTPException
from pydantic import BaseModel,Field
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.db import get_db,SessionLocal
from app.core.redis import redis
from app.auth.deps import current_user
from app.auth.security import decode_token
from app.db.models import User,Story,StoryVersion
from app.llm.providers import grok_client
from app.narrative.prompts import build_messages
from app.core.config import settings
router=APIRouter()
class Generate(BaseModel):
 prompt:str=Field(min_length=5,max_length=12000)
 mode:str="LIGHT"
 title:str="Untitled story"
@router.post("/generate")
async def generate(req:Generate,user:User=Depends(current_user),db:AsyncSession=Depends(get_db)):
 try: msgs=build_messages(req.mode,req.prompt)
 except ValueError as e: raise HTTPException(422,str(e))
 stream=await grok_client().chat.completions.create(model=settings.grok_model,messages=msgs,stream=True)
 parts=[]
 async for event in stream:
  p=event.choices[0].delta.content
  if p: parts.append(p)
 content="".join(parts)
 story=Story(user_id=user.id,title=req.title,mode=req.mode.upper());db.add(story);await db.flush()
 db.add(StoryVersion(story_id=story.id,version=1,prompt=req.prompt,content=content));await db.commit()
 return {"story_id":str(story.id),"version":1,"content":content}
@router.websocket("/ws/{stream_id}")
async def stream_ws(ws:WebSocket,stream_id:str):
 await ws.accept()
 try:
  data=await ws.receive_json()
  uid=decode_token(data["token"])
  async with SessionLocal() as db:
   user=await db.scalar(select(User).where(User.id==uid))
   if not user: await ws.close(code=4401);return
   msgs=build_messages(data.get("mode","LIGHT"),data["prompt"])
   key="originx:stream:"+stream_id
   await redis.delete(key);await redis.hset(key,mapping={"status":"running","owner":str(user.id)});await redis.expire(key,86400)
   story=Story(user_id=user.id,title=data.get("title","Untitled story"),mode=data.get("mode","LIGHT").upper());db.add(story);await db.flush()
   ver=StoryVersion(story_id=story.id,version=1,prompt=data["prompt"],content="");db.add(ver);await db.commit()
   llm=await grok_client().chat.completions.create(model=settings.grok_model,messages=msgs,stream=True)
   content=""
   async for event in llm:
    part=event.choices[0].delta.content
    if part:
     content+=part;eid=await redis.xadd(key,{"type":"delta","text":part},maxlen=50000)
     ver.content=content;await db.commit()
     await ws.send_json({"id":eid,"type":"delta","text":part})
   await redis.xadd(key,{"type":"done","story_id":str(story.id)});await redis.hset(key,"status","done")
   await ws.send_json({"type":"done","story_id":str(story.id)})
 except WebSocketDisconnect: pass
 except Exception as e:
  try: await ws.send_json({"type":"error","message":str(e)});await ws.close(code=1011)
  except Exception: pass
