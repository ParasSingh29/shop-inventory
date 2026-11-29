# IMPORTS
import os
from typing import Annotated
from fastapi import Depends
from sqlmodel import Session, SQLModel, create_engine

#DATABASE ENGINE CONFIGURATION
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./shop.db")

connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(
    DATABASE_URL,
    connect_args=connect_args,
)

#CREATE ALL SQLMODEL TABLES IN shop.db IF NOT EXIST
def create_db_and_tables() -> None:
    SQLModel.metadata.create_all(engine)

#OPEN FRESH DATABASE SESSION
def get_session():
    with Session(engine) as session:
        yield session

#REUSABLE FASTAPI DEPENDENCY
SessionDep = Annotated[Session, Depends(get_session)]        