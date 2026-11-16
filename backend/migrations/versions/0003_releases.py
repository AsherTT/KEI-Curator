"""添加不可覆盖人工核对与固定派生交付记录。"""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = "0003_releases"
down_revision = "0002_processing"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "processing_reviews",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("attempt_id", sa.Uuid(), nullable=False),
        sa.Column("revision", sa.Integer(), nullable=False),
        sa.Column("idempotency_key", sa.String(128), nullable=False),
        sa.Column("request_digest", sa.String(64), nullable=False),
        sa.Column("decision", sa.String(20), nullable=False),
        sa.Column("reviewer", sa.String(200), nullable=False),
        sa.Column("note", sa.Text(), nullable=False),
        sa.Column("scope", postgresql.JSONB(), nullable=False),
        sa.Column("confirmed_items", postgresql.JSONB(), nullable=False),
        sa.Column("policy_version", sa.String(40), nullable=False),
        sa.Column("evidence_sha256", sa.String(64), nullable=False),
        sa.Column("evidence", postgresql.JSONB(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["attempt_id"], ["processing_attempts.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("attempt_id", "revision", name="uq_review_revision"),
        sa.UniqueConstraint("attempt_id", "idempotency_key", name="uq_review_key"),
        sa.CheckConstraint("revision > 0", name="review_revision"),
        sa.CheckConstraint(
            "decision IN ('approved','rejected')", name="review_decision"
        ),
    )
    op.create_index(
        "ix_processing_reviews_attempt_id", "processing_reviews", ["attempt_id"]
    )
    op.create_table(
        "derived_releases",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("attempt_id", sa.Uuid(), nullable=False),
        sa.Column("review_id", sa.Uuid(), nullable=False),
        sa.Column("idempotency_key", sa.String(128), nullable=False),
        sa.Column("request_digest", sa.String(64), nullable=False),
        sa.Column("manifest", postgresql.JSONB(), nullable=False),
        sa.Column("manifest_sha256", sa.String(64), nullable=False),
        sa.Column("zip_sha256", sa.String(64), nullable=False),
        sa.Column("zip_byte_size", sa.BigInteger(), nullable=False),
        sa.Column("published_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("withdrawn_at", sa.DateTime(timezone=True)),
        sa.Column("withdrawal_reason", sa.Text()),
        sa.ForeignKeyConstraint(["attempt_id"], ["processing_attempts.id"]),
        sa.ForeignKeyConstraint(["review_id"], ["processing_reviews.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("attempt_id", name="uq_release_attempt"),
        sa.UniqueConstraint("review_id", name="uq_release_review"),
        sa.CheckConstraint("zip_byte_size >= 0", name="release_zip_size"),
        sa.CheckConstraint(
            "(withdrawn_at IS NULL AND withdrawal_reason IS NULL) OR "
            "(withdrawn_at IS NOT NULL AND withdrawal_reason IS NOT NULL "
            "AND length(trim(withdrawal_reason)) > 0)",
            name="release_withdrawal",
        ),
    )
    op.create_index(
        "ix_derived_releases_attempt_id", "derived_releases", ["attempt_id"]
    )


def downgrade() -> None:
    op.drop_table("derived_releases")
    op.drop_table("processing_reviews")
