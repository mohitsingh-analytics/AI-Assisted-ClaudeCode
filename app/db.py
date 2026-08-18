import os
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# Database URL from environment, defaults to SQLite for PoC
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./expenseflow.db")

# SQLite requires check_same_thread=False for testing
if "sqlite" in DATABASE_URL:
    engine = create_engine(
        DATABASE_URL,
        connect_args={"check_same_thread": False}
    )
else:
    engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def init_db():
    """Create all tables in the database."""
    Base.metadata.create_all(bind=engine)
