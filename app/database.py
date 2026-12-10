import os
from urllib.parse import quote_plus

# For converting the password containing spaces and special characters to db understandable form
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

load_dotenv()

DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_HOST = os.getenv("DB_HOST")
DB_NAME = os.getenv("DB_NAME")

if not DB_USER:
    raise RuntimeError("Missing DB_USER in .env")

if not DB_PASSWORD:
    raise RuntimeError("Missing DB_PASSWORD in .env")

if not DB_HOST:
    raise RuntimeError("Missing DB_HOST in .env")

SQLALCHEMY_DATABASE_URL = (
    f"postgresql://{DB_USER}:{quote_plus(DB_PASSWORD)}@{DB_HOST}/{DB_NAME}"
)

engine = create_engine(SQLALCHEMY_DATABASE_URL)
# An engine is the central object SQLAlchemy uses to manage communication with your database. It also manages a connection pool. Imagine your API receives 100 requests.

# Connection Pool -> Instead of establishing a completely new database connection for every request and throwing it away afterward, SQLAlchemy can reuse existing connections.

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
# A SQLAlchemy Session is an object that manages your interactions with the database.Expression	What it gives you

# sessionmaker()	A session factory
# SessionLocal	Your configured session factory
# SessionLocal()	A new Session object
# db	A reference to that Session object

# Flushing is the process of sending pending changes in a SQLAlchemy Session to the database by executing the necessary SQL statements.

# You can say it is way of trial and error, where you can test the actual thing you have added/updated or anything, check how it works with db, without actually commiting it. you can say it as testing phase

Base = declarative_base()

# ORM stands for Object Relational Mapper.

# It allows you to work with database tables and records using Python classes and objects instead of writing SQL for every operation.

# BASE CLASS (SQLAlchemy ORM)

# declarative_base() creates a base class that serves as the foundation
# for defining SQLAlchemy ORM models.

# All our database models (Post, User, Vote, etc.) inherit from this Base.
# This allows SQLAlchemy to recognize these classes as ORM models and
# map them to their corresponding database tables.

# Base also maintains metadata containing information about registered
# models, including their tables, columns, and relationships.

# IMPORTANT:
# Creating Base does NOT create tables in the database.
# It only provides the foundation and metadata for our ORM models.
# Alembic uses this metadata to manage database migrations.


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# YIELD

# yield turns this function into a generator function.
# Unlike return, it provides a value without immediately terminating
# the function. Execution pauses at yield and resumes when requested.

# In FastAPI dependencies, yield provides the database session to the
# endpoint. After the request's dependency lifecycle, execution resumes,
# allowing the finally block to close the session.
