import asyncio
from logging.config import fileConfig
from sqlalchemy import pool
from sqlalchemy.ext.asyncio import async_engine_from_config
from alembic import context
from app.core.config import settings
from app.db.models import Base
config=context.config
config.set_main_option("sqlalchemy.url",settings.database_url.replace("%","%%"))
if config.config_file_name: fileConfig(config.config_file_name)
target_metadata=Base.metadata
def offline():
    context.configure(url=settings.database_url,target_metadata=target_metadata,literal_binds=True,dialect_opts={"paramstyle":"named"})
    with context.begin_transaction(): context.run_migrations()
def migrate(connection):
    context.configure(connection=connection,target_metadata=target_metadata)
    with context.begin_transaction(): context.run_migrations()
async def online():
    connectable=async_engine_from_config(config.get_section(config.config_ini_section),prefix="sqlalchemy.",poolclass=pool.NullPool)
    async with connectable.connect() as c: await c.run_sync(migrate)
    await connectable.dispose()
if context.is_offline_mode(): offline()
else: asyncio.run(online())
