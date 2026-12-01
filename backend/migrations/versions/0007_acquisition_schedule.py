"""Persist scheduler run association and outstanding source backoff."""

import sqlalchemy as sa
from alembic import op

revision = "0007_acquisition_schedule"
down_revision = "0006_roboflow_export_state"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "sources", sa.Column("acquisition_retry_not_before", sa.DateTime(timezone=True))
    )
    for table in ("subscription_check_attempts", "acquisition_attempts"):
        op.add_column(table, sa.Column("scheduler_run_id", sa.Uuid()))
    op.execute(
        """
        WITH waits AS (
            SELECT sub.source_id, attempt.retry_not_before AS expiry
            FROM subscription_check_attempts attempt
            JOIN subscription_checks task ON task.id = attempt.check_id
            JOIN subscriptions sub ON sub.id = task.subscription_id
            WHERE attempt.retry_not_before > CURRENT_TIMESTAMP
            UNION ALL
            SELECT sub.source_id,
                CASE
                    WHEN clock.value LIKE '____-__-__T%'
                        AND pg_input_is_valid(clock.value, 'timestamp with time zone')
                    THEN clock.value::timestamptz
                END
            FROM acquisition_attempts attempt
            JOIN acquisition_tasks task ON task.id = attempt.task_id
            JOIN subscriptions sub ON sub.id = task.subscription_id
            CROSS JOIN LATERAL (
                SELECT attempt.roboflow_export_state ->> 'retry_not_before' AS value
            ) clock
            WHERE clock.value IS NOT NULL
        ), latest AS (
            SELECT source_id, max(expiry) AS expiry
            FROM waits WHERE expiry > CURRENT_TIMESTAMP GROUP BY source_id
        )
        UPDATE sources SET acquisition_retry_not_before = latest.expiry
        FROM latest WHERE sources.id = latest.source_id
        """
    )


def downgrade() -> None:
    for table in ("acquisition_attempts", "subscription_check_attempts"):
        op.drop_column(table, "scheduler_run_id")
    op.drop_column("sources", "acquisition_retry_not_before")
