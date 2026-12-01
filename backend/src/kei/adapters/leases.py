"""PostgreSQL session advisory leases for acquisition workers."""

import hashlib
from collections.abc import Iterator
from contextlib import contextmanager
from uuid import UUID

from sqlalchemy import Connection, Engine, create_engine, text
from sqlalchemy.pool import NullPool


class LeaseLost(RuntimeError):
    pass


def lease_key(scope: bytes, identity: UUID) -> int:
    return int.from_bytes(
        hashlib.blake2b(scope + identity.bytes, digest_size=8).digest(), signed=True
    )


def require_lease(connection: Connection) -> None:
    if connection.invalidated or connection.closed:
        raise LeaseLost("执行租约已失去。")


@contextmanager
def advisory_lease(engine: Engine, key: int) -> Iterator[Connection | None]:
    dedicated = create_engine(
        engine.url,
        poolclass=NullPool,
        hide_parameters=True,
        connect_args={"connect_timeout": 3},
    )
    try:
        with dedicated.connect() as connection:
            acquired = connection.scalar(
                text("SELECT pg_try_advisory_lock(:key)"), {"key": key}
            )
            connection.commit()
            try:
                yield connection if acquired else None
            finally:
                if acquired and not connection.invalidated:
                    connection.rollback()
                    connection.execute(
                        text("SELECT pg_advisory_unlock(:key)"), {"key": key}
                    )
                    connection.commit()
    finally:
        dedicated.dispose()
