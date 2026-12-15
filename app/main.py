import os
import psycopg

# from psycopg.rows import dict_row
# from dotenv import load_dotenv
from fastapi import FastAPI
import time
from . import models
from .database import engine
from .routers import post, user, auth

models.Base.metadata.create_all(bind=engine)
# Its main function is to automatically build your physical database tables from your Python classes if they DO NOT EXIST yet.


app = FastAPI()

# load_dotenv()

# while True:
#     try:
#         conn = psycopg.connect(
#             dbname=os.getenv("DB_NAME"),
#             user=os.getenv("DB_USER"),
#             password=os.getenv("DB_PASSWORD"),
#             host=os.getenv("DB_HOST"),
#             port=os.getenv("DB_PORT"),
#         )

#         cur = conn.cursor(row_factory=dict_row)
#         print("Database connection was successful!")
#         break

#     except psycopg.Error as error:
#         print("Connection to database failed")
#         print(f"Error: {error}")
#         time.sleep(2)

app.include_router(post.router)
app.include_router(user.router)
app.include_router(auth.router)


@app.get("/")
def root():
    return {"message": "Hello World"}
