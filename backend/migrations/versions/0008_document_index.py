"""Add the rebuildable document index and fixed citation locators."""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import ARRAY, JSONB

revision = "0008_document_index"
down_revision = "0007_acquisition_schedule"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "document_index",
        sa.Column("slot", sa.Integer, primary_key=True, autoincrement=False),
        sa.Column("generation", sa.Uuid, nullable=False),
        sa.Column("indexer_version", sa.String(40), nullable=False),
        sa.Column("built_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("slot = 1", name="document_index_singleton"),
    )
    op.create_table(
        "document_citations",
        sa.Column("id", sa.Uuid, primary_key=True),
        sa.Column(
            "version_id", sa.Uuid, sa.ForeignKey("asset_versions.id"), nullable=False
        ),
        sa.Column("release_id", sa.Uuid, sa.ForeignKey("derived_releases.id")),
        sa.Column("input_sha256", sa.String(64), nullable=False),
        sa.Column("position", sa.Integer, nullable=False),
        sa.Column("locator", JSONB, nullable=False),
        sa.Column("excerpt", sa.Text, nullable=False),
        sa.Column("searchable", sa.Text, nullable=False),
        sa.Column("grams", ARRAY(sa.Text), nullable=False),
    )
    op.create_index(
        "ix_document_citations_grams",
        "document_citations",
        ["grams"],
        postgresql_using="gin",
    )
    op.create_index(
        "ix_document_citations_target",
        "document_citations",
        ["version_id", "release_id"],
    )


def downgrade() -> None:
    op.drop_table("document_citations")
    op.drop_table("document_index")
