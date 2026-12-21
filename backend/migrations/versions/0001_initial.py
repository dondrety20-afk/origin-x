"""Initial OriginX schema."""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql
revision="0001_initial"
down_revision=None
branch_labels=None
depends_on=None
def upgrade():
    op.create_table("users",sa.Column("id",postgresql.UUID(as_uuid=True),primary_key=True),sa.Column("email",sa.String(320),unique=True),sa.Column("password_hash",sa.String(255)),sa.Column("wallet_address",sa.String(64),unique=True),sa.Column("is_admin",sa.Boolean(),nullable=False,server_default=sa.false()),sa.Column("created_at",sa.DateTime(timezone=True),nullable=False,server_default=sa.func.now()))
    op.create_table("stories",sa.Column("id",postgresql.UUID(as_uuid=True),primary_key=True),sa.Column("user_id",postgresql.UUID(as_uuid=True),sa.ForeignKey("users.id",ondelete="CASCADE"),nullable=False),sa.Column("title",sa.String(240),nullable=False),sa.Column("mode",sa.String(16),nullable=False),sa.Column("created_at",sa.DateTime(timezone=True),nullable=False,server_default=sa.func.now()),sa.Column("updated_at",sa.DateTime(timezone=True),nullable=False,server_default=sa.func.now()))
    op.create_table("story_versions",sa.Column("id",postgresql.UUID(as_uuid=True),primary_key=True),sa.Column("story_id",postgresql.UUID(as_uuid=True),sa.ForeignKey("stories.id",ondelete="CASCADE"),nullable=False),sa.Column("version",sa.Integer(),nullable=False),sa.Column("prompt",sa.Text(),nullable=False),sa.Column("content",sa.Text(),nullable=False),sa.Column("created_at",sa.DateTime(timezone=True),nullable=False,server_default=sa.func.now()),sa.UniqueConstraint("story_id","version"))
    op.create_table("ledger_entries",sa.Column("id",postgresql.UUID(as_uuid=True),primary_key=True),sa.Column("user_id",postgresql.UUID(as_uuid=True),sa.ForeignKey("users.id"),nullable=False),sa.Column("delta",sa.Integer(),nullable=False),sa.Column("reason",sa.String(40),nullable=False),sa.Column("provider_ref",sa.String(200),unique=True),sa.Column("created_at",sa.DateTime(timezone=True),nullable=False,server_default=sa.func.now()))
    op.create_table("usage_events",sa.Column("id",postgresql.UUID(as_uuid=True),primary_key=True),sa.Column("user_id",postgresql.UUID(as_uuid=True),sa.ForeignKey("users.id"),nullable=False),sa.Column("engine",sa.String(20),nullable=False),sa.Column("provider",sa.String(20),nullable=False),sa.Column("model",sa.String(100),nullable=False),sa.Column("input_tokens",sa.Integer(),nullable=False),sa.Column("output_tokens",sa.Integer(),nullable=False),sa.Column("estimated_cost_usd",sa.Numeric(12,6),nullable=False),sa.Column("created_at",sa.DateTime(timezone=True),nullable=False,server_default=sa.func.now()))
    op.create_index("ix_stories_user_created","stories",["user_id","created_at"])
    op.create_index("ix_usage_created_engine","usage_events",["created_at","engine"])
def downgrade():
    for t in ("usage_events","ledger_entries","story_versions","stories","users"): op.drop_table(t)
