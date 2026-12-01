"""保存官方响应快照、重试时间与固定任务获取尝试。"""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = "0005_official_acquisition"
down_revision = "0004_subscriptions"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "subscription_check_attempts",
        sa.Column("retry_not_before", sa.DateTime(timezone=True)),
    )
    op.add_column("acquisition_tasks", sa.Column("snapshot", postgresql.JSONB()))
    op.add_column("upstream_observations", sa.Column("snapshot", postgresql.JSONB()))
    op.create_table(
        "acquisition_attempts",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("task_id", sa.Uuid(), nullable=False),
        sa.Column("number", sa.Integer(), nullable=False),
        sa.Column("status", sa.String(20), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("started_at", sa.DateTime(timezone=True)),
        sa.Column("finished_at", sa.DateTime(timezone=True)),
        sa.Column("error_code", sa.String(80)),
        sa.Column("error_message", sa.Text()),
        sa.Column("asset_version_id", sa.Uuid()),
        sa.ForeignKeyConstraint(["task_id"], ["acquisition_tasks.id"]),
        sa.ForeignKeyConstraint(["asset_version_id"], ["asset_versions.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("task_id", "number", name="uq_acquisition_attempt_number"),
        sa.CheckConstraint("number > 0", name="acquisition_attempt_number"),
        sa.CheckConstraint(
            "status IN ('queued','running','succeeded','failed','interrupted')",
            name="acquisition_attempt_status",
        ),
    )
    op.create_index(
        "ix_acquisition_attempts_task_id", "acquisition_attempts", ["task_id"]
    )


def downgrade() -> None:
    op.drop_table("acquisition_attempts")
    op.drop_column("upstream_observations", "snapshot")
    op.drop_column("acquisition_tasks", "snapshot")
    op.drop_column("subscription_check_attempts", "retry_not_before")
