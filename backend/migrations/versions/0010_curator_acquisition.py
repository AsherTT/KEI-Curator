"""Store Curator conversation history and controlled acquisition links."""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import JSONB

revision = "0010_curator_acquisition"
down_revision = "0009_curator_tasks"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "curator_tasks",
        sa.Column(
            "turns", JSONB, nullable=False, server_default=sa.text("'[]'::jsonb")
        ),
    )
    op.add_column("curator_tasks", sa.Column("investigation", JSONB))
    op.add_column("curator_tasks", sa.Column("acquisition", JSONB))


def downgrade() -> None:
    op.drop_column("curator_tasks", "acquisition")
    op.drop_column("curator_tasks", "investigation")
    op.drop_column("curator_tasks", "turns")
