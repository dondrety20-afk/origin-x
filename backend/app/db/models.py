import uuid
from datetime import datetime
from sqlalchemy import String,Text,Integer,DateTime,Boolean,ForeignKey,Numeric,UniqueConstraint,func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import DeclarativeBase,Mapped,mapped_column,relationship
class Base(DeclarativeBase): pass
class User(Base):
 __tablename__="users"
 id:Mapped[uuid.UUID]=mapped_column(UUID(as_uuid=True),primary_key=True,default=uuid.uuid4)
 email:Mapped[str|None]=mapped_column(String(320),unique=True)
 password_hash:Mapped[str|None]=mapped_column(String(255))
 wallet_address:Mapped[str|None]=mapped_column(String(64),unique=True)
 is_admin:Mapped[bool]=mapped_column(Boolean,default=False)
 created_at:Mapped[datetime]=mapped_column(DateTime(timezone=True),server_default=func.now())
class Story(Base):
 __tablename__="stories"
 id:Mapped[uuid.UUID]=mapped_column(UUID(as_uuid=True),primary_key=True,default=uuid.uuid4)
 user_id:Mapped[uuid.UUID]=mapped_column(ForeignKey("users.id",ondelete="CASCADE"))
 title:Mapped[str]=mapped_column(String(240))
 mode:Mapped[str]=mapped_column(String(16))
 created_at:Mapped[datetime]=mapped_column(DateTime(timezone=True),server_default=func.now())
 updated_at:Mapped[datetime]=mapped_column(DateTime(timezone=True),server_default=func.now(),onupdate=func.now())
 versions:Mapped[list["StoryVersion"]]=relationship(order_by="StoryVersion.version")
class StoryVersion(Base):
 __tablename__="story_versions"
 id:Mapped[uuid.UUID]=mapped_column(UUID(as_uuid=True),primary_key=True,default=uuid.uuid4)
 story_id:Mapped[uuid.UUID]=mapped_column(ForeignKey("stories.id",ondelete="CASCADE"))
 version:Mapped[int]=mapped_column(Integer)
 prompt:Mapped[str]=mapped_column(Text)
 content:Mapped[str]=mapped_column(Text)
 created_at:Mapped[datetime]=mapped_column(DateTime(timezone=True),server_default=func.now())
 __table_args__=(UniqueConstraint("story_id","version"),)
class LedgerEntry(Base):
 __tablename__="ledger_entries"
 id:Mapped[uuid.UUID]=mapped_column(UUID(as_uuid=True),primary_key=True,default=uuid.uuid4)
 user_id:Mapped[uuid.UUID]=mapped_column(ForeignKey("users.id"))
 delta:Mapped[int]=mapped_column(Integer)
 reason:Mapped[str]=mapped_column(String(40))
 provider_ref:Mapped[str|None]=mapped_column(String(200),unique=True)
 created_at:Mapped[datetime]=mapped_column(DateTime(timezone=True),server_default=func.now())
class UsageEvent(Base):
 __tablename__="usage_events"
 id:Mapped[uuid.UUID]=mapped_column(UUID(as_uuid=True),primary_key=True,default=uuid.uuid4)
 user_id:Mapped[uuid.UUID]=mapped_column(ForeignKey("users.id"))
 engine:Mapped[str]=mapped_column(String(20))
 provider:Mapped[str]=mapped_column(String(20))
 model:Mapped[str]=mapped_column(String(100))
 input_tokens:Mapped[int]=mapped_column(Integer)
 output_tokens:Mapped[int]=mapped_column(Integer)
 estimated_cost_usd:Mapped[float]=mapped_column(Numeric(12,6))
 created_at:Mapped[datetime]=mapped_column(DateTime(timezone=True),server_default=func.now())
