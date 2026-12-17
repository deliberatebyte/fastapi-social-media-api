from fastapi import APIRouter, HTTPException, status, Response, Depends
from typing import List
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session
from ..database import get_db
from .. import models, schemas, oauth2

router = APIRouter(
    prefix="/posts",
    tags=["Posts"],
)


@router.get("/", response_model=List[schemas.Post])
def get_posts(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(oauth2.get_current_user),
):
    # cur.execute("""SELECT * FROM posts """)
    # posts = cur.fetchall()
    posts = db.query(models.Post).all()
    return posts


@router.get("/latest", response_model=schemas.Post)
def latest_posts(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(oauth2.get_current_user),
):
    # cur.execute("""SELECT * FROM posts ORDER BY created_at DESC LIMIT 1""")
    # latest_post = cur.fetchone()

    latest_post = db.query(models.Post).filter(models.Post.user_id == current_user.id).order_by(models.Post.created_at.desc()).first()
    return latest_post


@router.get("/{id}", response_model=schemas.Post)
def get_post(
    id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(oauth2.get_current_user),
):
    # cur.execute("""SELECT * FROM posts WHERE id = (%s) """, (id,))
    # post = cur.fetchone()
    post = db.query(models.Post).filter(models.Post.id == id).first()

    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"post with id: {id} was not found",
        )

    if post.user_id != current_user.id: 
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Not authorized to perform requested action",
        )
        # response.status_code = status.HTTP_404_NOT_FOUND
        # return {"message": f"post with id: {id} was not found"}

    return post


@router.post("/", status_code=status.HTTP_201_CREATED, response_model=schemas.Post)
def create_posts(
    post: schemas.PostCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(oauth2.get_current_user),
):
    try:
        # query = "INSERT INTO posts (title, content, published) VALUES (%s,%s,%s) RETURNING *"
        # cur.execute(query, (post.title, post.content, post.published))
        # new_post = cur.fetchone()
        # conn.commit()
        # print(post.model_dump())

        new_post = models.Post(
            **post.model_dump(),
            user_id=current_user.id,
        )
        db.add(new_post)
        db.commit()
        db.refresh(new_post)

        return new_post

    except SQLAlchemyError:
        db.rollback()
        raise

    # Never use f-strings or string concatenation to insert user input into SQL.
    # It can lead to SQL Injection, where attackers inject malicious SQL commands.
    #
    # Always use parameterized queries:
    # cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
    #
    # %s = placeholder; (username,) = actual parameter (tuple).
    # This keeps user input separate from SQL code.
    # Psycopg treats parameters as data, not executable SQL.


@router.put("/{id}", response_model=schemas.Post)
def update_post(
    post: schemas.PostUpdate,
    id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(oauth2.get_current_user),
):
    # cur.execute(
    #     """UPDATE posts SET title = %s, content = %s, published = %s WHERE id = %s RETURNING * """,
    #     (
    #         post.title,
    #         post.content,
    #         post.published,
    #         id,
    #     ),
    # )
    # updated_post = cur.fetchone()
    # conn.commit()

    updated_query = db.query(models.Post).filter(models.Post.id == id)
    updated_post = updated_query.first()

    if updated_post == None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"post with id: {id} does not exist",
        )

    if updated_post.user_id != current_user.id: 
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Not authorized to perform requested action",
        )
    
    updated_query.update(
        {getattr(models.Post, key): value for key, value in post.model_dump().items()},
        synchronize_session=False,
    )
    db.commit()

    return updated_query.first()


@router.delete("/{id}")
def delete_post(
    id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(oauth2.get_current_user),
):
    # cur.execute("""DELETE FROM posts WHERE id = %s RETURNING *""", (id,))
    # deleted_post = cur.fetchone()
    # conn.commit()

    # Approach B: Bulk query deletion

    # post = db.query(models.Post).filter(models.Post.id == id)
    # post.delete(synchronize_session=False)
    # db.commit()

    # Works with a Query object
    # - Doesn't need to retrieve the Post object.
    # - Directly deletes matching database rows.
    # - Does not synchronize the session's in-memory objects when using False.

    deleted_post = db.query(models.Post).filter(models.Post.id == id).first()

    if deleted_post == None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"post with id: {id} does not exist",
        )

    if deleted_post.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Not authorized to perform requested action",
        )

    db.delete(deleted_post)
    db.commit()

    return Response(status_code=status.HTTP_204_NO_CONTENT)

# post.model_dump()
# Converts a Pydantic model instance into a Python dictionary (not JSON).
#
# Example:
# {
#     "title": "New title",
#     "content": "Updated content",
#     "published": True
# }


# 1. Using ** to unpack a dictionary into keyword arguments (POST)
        # new_post = models.Post(
        #     **post.model_dump(),
        #     user_id=current_user.id,
        # )

# Equivalent to:
        # new_post = models.Post(
        #     title="New title",
        #     content="Updated content",
        #     published=True,
        #     user_id=current_user.id,
        # )
# Here, ** unpacks dictionary key-value pairs into keyword arguments
# accepted by the SQLAlchemy model constructor.


# 2. Using .items() and getattr() to build a dictionary (PUT)
        # update_data = {
        #     getattr(models.Post, key): value
        #     for key, value in post.model_dump().items()
        # }

# How it works:
# .items() returns dictionary key-value pairs.
# for key, value unpacks each pair.
# getattr(models.Post, key) dynamically retrieves a model attribute.
#
# Example:
# key = "title"
# value = "New title"
#
# getattr(models.Post, "title") is equivalent to models.Post.title.
#
# Resulting dictionary:
# {
#     models.Post.title: "New title",
#     models.Post.content: "Updated content",
#     models.Post.published: True
# }
#
# Notice: The original dictionary has string keys ("title", "content").
# The new dictionary has SQLAlchemy column attributes as keys.


        # updated_query.update(
        #     update_data,
        #     synchronize_session=False,
        # )

# SQLAlchemy uses the column attributes as keys to identify which
# database columns to update, and the corresponding values as new values.
#
# Conceptually:
# UPDATE posts
# SET title = 'New title', content = 'Updated content'
# WHERE id = 1
#
# Key distinction:
# **dictionary -> unpacks entries into keyword arguments.
# Dictionary comprehension -> constructs a new dictionary.
# getattr() -> retrieves an attribute dynamically using its string name.

