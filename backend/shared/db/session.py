from sqlmodel import create_engine, Session, SQLModel
from backend.shared.config.settings import settings
from typing import Generator

# Create the engine
# check_same_thread is needed for SQLite, but we are using Postgres. 
# However, for local dev without docker, one might use sqlite.
# We will strictly follow the prompt which says POSTGRES.

engine = create_engine(settings.DATABASE_URL, echo=(settings.LOG_LEVEL == "DEBUG"))

def get_session() -> Generator[Session, None, None]:
    with Session(engine) as session:
        yield session

def init_db():
    SQLModel.metadata.create_all(engine)
