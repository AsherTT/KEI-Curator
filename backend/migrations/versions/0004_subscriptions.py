"""创建订阅、检查尝试、上游观察与固定待获取任务。"""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = "0004_subscriptions"
down_revision = "0003_releases"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "subscriptions",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("source_id", sa.Uuid(), nullable=False),
        sa.Column("asset_id", sa.Uuid(), nullable=False),
        sa.Column("name", sa.String(200), nullable=False),
        sa.Column("idempotency_key", sa.String(128), nullable=False),
        sa.Column("request_digest", sa.String(64), nullable=False),
        sa.Column("target", postgresql.JSONB(), nullable=False),
        sa.Column("target_sha256", sa.String(64), nullable=False),
        sa.Column("schedule", sa.String(20), nullable=False),
        sa.Column("timezone", sa.String(40), nullable=False),
        sa.Column("enabled", sa.Boolean(), nullable=False),
        sa.Column("checkpoint", sa.Text()),
        sa.Column("checkpoint_revision", sa.Integer(), nullable=False),
        sa.Column("last_checked_at", sa.DateTime(timezone=True)),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["source_id"], ["sources.id"]),
        sa.ForeignKeyConstraint(["asset_id"], ["assets.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "source_id", "idempotency_key", name="uq_subscription_idempotency"
        ),
        sa.UniqueConstraint("asset_id", "target_sha256", name="uq_subscription_target"),
        sa.CheckConstraint(
            "schedule IN ('manual','daily')", name="subscription_schedule"
        ),
        sa.CheckConstraint("timezone = 'Asia/Shanghai'", name="subscription_timezone"),
        sa.CheckConstraint("checkpoint_revision >= 0", name="subscription_checkpoint"),
    )
    op.create_index("ix_subscriptions_source_id", "subscriptions", ["source_id"])
    op.create_index("ix_subscriptions_asset_id", "subscriptions", ["asset_id"])
    op.create_table(
        "subscription_checks",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("subscription_id", sa.Uuid(), nullable=False),
        sa.Column("idempotency_key", sa.String(128), nullable=False),
        sa.Column("checkpoint_revision", sa.Integer(), nullable=False),
        sa.Column("checkpoint_before", sa.Text()),
        sa.Column("outcome", sa.String(20)),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["subscription_id"], ["subscriptions.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "subscription_id",
            "idempotency_key",
            name="uq_subscription_check_idempotency",
        ),
        sa.CheckConstraint(
            "checkpoint_revision >= 0", name="subscription_check_checkpoint"
        ),
        sa.CheckConstraint(
            "outcome IS NULL OR outcome IN ('changed','unchanged')",
            name="subscription_check_outcome",
        ),
    )
    op.create_index(
        "ix_subscription_checks_subscription_id",
        "subscription_checks",
        ["subscription_id"],
    )
    op.create_table(
        "subscription_check_attempts",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("check_id", sa.Uuid(), nullable=False),
        sa.Column("number", sa.Integer(), nullable=False),
        sa.Column("status", sa.String(20), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("started_at", sa.DateTime(timezone=True)),
        sa.Column("finished_at", sa.DateTime(timezone=True)),
        sa.Column("error_code", sa.String(80)),
        sa.Column("error_message", sa.Text()),
        sa.ForeignKeyConstraint(["check_id"], ["subscription_checks.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "check_id", "number", name="uq_subscription_check_attempt_number"
        ),
        sa.CheckConstraint("number > 0", name="subscription_check_attempt_number"),
        sa.CheckConstraint(
            "status IN ('queued','running','succeeded','failed','interrupted')",
            name="subscription_check_attempt_status",
        ),
    )
    op.create_index(
        "ix_subscription_check_attempts_check_id",
        "subscription_check_attempts",
        ["check_id"],
    )
    op.create_table(
        "acquisition_tasks",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("subscription_id", sa.Uuid(), nullable=False),
        sa.Column("target", postgresql.JSONB(), nullable=False),
        sa.Column("revision", sa.String(200), nullable=False),
        sa.Column("representation", sa.String(80), nullable=False),
        sa.Column("upstream_updated_at", sa.DateTime(timezone=True)),
        sa.Column("status", sa.String(20), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["subscription_id"], ["subscriptions.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "subscription_id",
            "revision",
            "representation",
            name="uq_acquisition_target",
        ),
        sa.CheckConstraint("status = 'discovered'", name="acquisition_task_status"),
    )
    op.create_index(
        "ix_acquisition_tasks_subscription_id", "acquisition_tasks", ["subscription_id"]
    )
    op.create_table(
        "upstream_observations",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("check_id", sa.Uuid(), nullable=False),
        sa.Column("acquisition_task_id", sa.Uuid(), nullable=False),
        sa.Column("revision", sa.String(200), nullable=False),
        sa.Column("representation", sa.String(80), nullable=False),
        sa.Column("upstream_updated_at", sa.DateTime(timezone=True)),
        sa.Column("observed_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["check_id"], ["subscription_checks.id"]),
        sa.ForeignKeyConstraint(["acquisition_task_id"], ["acquisition_tasks.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "check_id",
            "revision",
            "representation",
            name="uq_upstream_observation_target",
        ),
    )
    op.create_index(
        "ix_upstream_observations_check_id", "upstream_observations", ["check_id"]
    )
    op.create_index(
        "ix_upstream_observations_acquisition_task_id",
        "upstream_observations",
        ["acquisition_task_id"],
    )


def downgrade() -> None:
    op.drop_table("upstream_observations")
    op.drop_table("acquisition_tasks")
    op.drop_table("subscription_check_attempts")
    op.drop_table("subscription_checks")
    op.drop_table("subscriptions")
