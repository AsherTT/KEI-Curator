"""Store Curator turns and their bounded, caller-scoped state."""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import JSONB

revision = "0009_curator_tasks"
down_revision = "0008_document_index"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "curator_tasks",
        sa.Column("id", sa.Uuid, primary_key=True),
        sa.Column("project", sa.String(80), nullable=False),
        sa.Column("caller", sa.String(96), nullable=False),
        sa.Column("first_step", sa.Uuid, nullable=False),
        sa.Column("step_id", sa.Uuid, nullable=False),
        sa.Column("submissions", JSONB, nullable=False),
        sa.Column("model_calls", sa.Integer, nullable=False),
        sa.Column("deadline", sa.DateTime(timezone=True), nullable=False),
        sa.Column("state", sa.String(16), nullable=False),
        sa.Column("need", JSONB, nullable=False),
        sa.Column("result", JSONB),
        sa.Column("reason", sa.Text),
        sa.Column("usage", JSONB),
        sa.UniqueConstraint("project", "caller", "first_step", name="uq_curator_start"),
    )


def downgrade() -> None:
    op.drop_table("curator_tasks")
