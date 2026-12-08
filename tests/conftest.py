"""Shared pytest fixtures."""

from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session, sessionmaker

from server.config.db.database import engine, get_db
from server.main import create_app


@pytest.fixture()
def client() -> Generator[TestClient, None, None]:
    """Yield a client whose DB work is rolled back after the test.

    The session is bound to an outer connection transaction using savepoints,
    so repository ``commit()`` calls still leave the database untouched.
    """
    connection = engine.connect()
    transaction = connection.begin()
    testing_session = sessionmaker(
        bind=connection,
        autoflush=False,
        expire_on_commit=False,
        join_transaction_mode="create_savepoint",
    )

    def override_get_db() -> Generator[Session, None, None]:
        db = testing_session()
        try:
            yield db
        finally:
            db.close()

    app = create_app()
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
    transaction.rollback()
    connection.close()
