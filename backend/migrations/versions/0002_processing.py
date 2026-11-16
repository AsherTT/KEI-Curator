"""创建固定输入加工运行、尝试和派生产物血缘。"""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = "0002_processing"
down_revision = "0001_catalog"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "processing_runs",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("version_id", sa.Uuid(), nullable=False),
        sa.Column("idempotency_key", sa.String(128), nullable=False),
        sa.Column("request_digest", sa.String(64), nullable=False),
        sa.Column("input_sha256", sa.String(64), nullable=False),
        sa.Column("input_byte_size", sa.BigInteger(), nullable=False),
        sa.Column("processor_name", sa.String(80), nullable=False),
        sa.Column("processor_version", sa.String(40), nullable=False),
        sa.Column("rule_version", sa.String(40), nullable=False),
        sa.Column("model_name", sa.String(200)),
        sa.Column("model_revision", sa.String(200)),
        sa.Column("config", postgresql.JSONB(), nullable=False),
        sa.Column("config_sha256", sa.String(64), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("input_byte_size >= 0", name="processing_run_input_size"),
        sa.ForeignKeyConstraint(["version_id"], ["asset_versions.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "version_id", "idempotency_key", name="uq_processing_run_idempotency"
        ),
    )
    op.create_index("ix_processing_runs_version_id", "processing_runs", ["version_id"])
    op.create_table(
        "processing_attempts",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("run_id", sa.Uuid(), nullable=False),
        sa.Column("number", sa.Integer(), nullable=False),
        sa.Column("status", sa.String(20), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("started_at", sa.DateTime(timezone=True)),
        sa.Column("finished_at", sa.DateTime(timezone=True)),
        sa.Column("error_code", sa.String(80)),
        sa.Column("error_message", sa.Text()),
        sa.Column("quality_report", postgresql.JSONB(), nullable=False),
        sa.Column("resources", postgresql.JSONB(), nullable=False),
        sa.CheckConstraint("number > 0", name="processing_attempt_number"),
        sa.CheckConstraint(
            "status IN ('queued','running','succeeded','failed','interrupted')",
            name="processing_attempt_status",
        ),
        sa.ForeignKeyConstraint(["run_id"], ["processing_runs.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("run_id", "number", name="uq_processing_attempt_number"),
    )
    op.create_index("ix_processing_attempts_run_id", "processing_attempts", ["run_id"])
    op.create_table(
        "processing_artifacts",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("attempt_id", sa.Uuid(), nullable=False),
        sa.Column("name", sa.String(100), nullable=False),
        sa.Column("kind", sa.String(50), nullable=False),
        sa.Column("content_sha256", sa.String(64), nullable=False),
        sa.Column("byte_size", sa.BigInteger(), nullable=False),
        sa.Column("media_type", sa.String(100), nullable=False),
        sa.Column("source_locator", postgresql.JSONB(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("byte_size >= 0", name="processing_artifact_size"),
        sa.ForeignKeyConstraint(["attempt_id"], ["processing_attempts.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("attempt_id", "name", name="uq_processing_artifact_name"),
    )
    op.create_index(
        "ix_processing_artifacts_attempt_id", "processing_artifacts", ["attempt_id"]
    )


def downgrade() -> None:
    op.drop_table("processing_artifacts")
    op.drop_table("processing_attempts")
    op.drop_table("processing_runs")
