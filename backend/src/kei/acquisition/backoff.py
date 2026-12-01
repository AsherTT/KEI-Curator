"""Persist upstream wait times at the source as well as in attempt history."""

from datetime import datetime
from uuid import UUID

from sqlalchemy import func, select, update
from sqlalchemy.orm import Session

from kei.adapters.database import Source, utc_now


def cooling_down(session: Session, source_id: UUID) -> bool:
    until = session.scalar(
        select(Source.acquisition_retry_not_before).where(Source.id == source_id)
    )
    return until is not None and utc_now() < until


def defer_source(session: Session, source_id: UUID, until: datetime) -> None:
    session.execute(
        update(Source)
        .where(Source.id == source_id)
        .values(
            acquisition_retry_not_before=func.greatest(
                Source.acquisition_retry_not_before, until
            )
        )
    )
