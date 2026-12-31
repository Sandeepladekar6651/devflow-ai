import pytest

from app.main import task_store


@pytest.fixture(autouse=True)
def clear_task_store():
    task_store.clear()

    yield

    task_store.clear()
