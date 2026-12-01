"""保存 Roboflow 固定导出尝试的等待预算与退避。"""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import JSONB

revision = "0006_roboflow_export_state"
down_revision = "0005_official_acquisition"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "acquisition_attempts",
        sa.Column("roboflow_export_state", JSONB(), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("acquisition_attempts", "roboflow_export_state")
