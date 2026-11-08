"""创建来源、资产、不可变版本和发布事件。"""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = "0001_catalog"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "sources",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("name", sa.String(200), nullable=False),
        sa.Column("origin_url", sa.Text()),
        sa.Column("license_name", sa.String(200)),
        sa.Column("usage_notes", sa.Text()),
        sa.Column("approved_for_use", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint(
            "NOT approved_for_use OR license_name IS NOT NULL",
            name="source_approval_requires_license",
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_table(
        "assets",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("source_id", sa.Uuid(), nullable=False),
        sa.Column("name", sa.String(200), nullable=False),
        sa.Column("kind", sa.String(20), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("kind IN ('text','table','image')", name="asset_kind"),
        sa.ForeignKeyConstraint(["source_id"], ["sources.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_assets_source_id", "assets", ["source_id"])
    op.create_table(
        "asset_versions",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("asset_id", sa.Uuid(), nullable=False),
        sa.Column("number", sa.Integer(), nullable=False),
        sa.Column("idempotency_key", sa.String(128), nullable=False),
        sa.Column("request_digest", sa.String(64), nullable=False),
        sa.Column("content_sha256", sa.String(64), nullable=False),
        sa.Column("byte_size", sa.BigInteger(), nullable=False),
        sa.Column("original_filename", sa.String(255), nullable=False),
        sa.Column("media_type", sa.String(100), nullable=False),
        sa.Column("upstream_version", sa.String(200)),
        sa.Column("source_published_at", sa.DateTime(timezone=True)),
        sa.Column("acquired_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("quality_status", sa.String(20), nullable=False),
        sa.Column("quality_report", postgresql.JSONB(), nullable=False),
        sa.CheckConstraint("number > 0 AND byte_size >= 0", name="version_size_number"),
        sa.CheckConstraint(
            "quality_status IN ('passed','failed')", name="quality_status"
        ),
        sa.ForeignKeyConstraint(["asset_id"], ["assets.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("asset_id", "number", name="uq_version_number"),
        sa.UniqueConstraint(
            "asset_id", "idempotency_key", name="uq_version_idempotency"
        ),
    )
    op.create_table(
        "publication_events",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("version_id", sa.Uuid(), nullable=False),
        sa.Column("action", sa.String(20), nullable=False),
        sa.Column("license_name", sa.String(200)),
        sa.Column("reason", sa.Text()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint(
            "action IN ('published','withdrawn')", name="publication_action"
        ),
        sa.ForeignKeyConstraint(["version_id"], ["asset_versions.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_publication_events_version_id", "publication_events", ["version_id"]
    )


def downgrade() -> None:
    op.drop_table("publication_events")
    op.drop_table("asset_versions")
    op.drop_table("assets")
    op.drop_table("sources")
