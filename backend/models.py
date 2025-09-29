from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime
from sqlalchemy.orm import declarative_base
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

Base = declarative_base()

class Todo(Base):
    __tablename__ = "todos"
    id = Column(Integer, primary_key=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    time = Column(DateTime, nullable=False)
    image = Column(String(500), nullable=True)  # store filename or URL
    owner = Column(String(200), nullable=False)  # Keycloak user id (sub)

# DB setup: SQLite DB in file
engine = create_engine("sqlite:///todos.db", connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine)

def init_db():
    Base.metadata.create_all(bind=engine)
