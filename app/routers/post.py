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
    get_current_user: int = Depends(oauth2.get_current_user),
):
    # cur.execute("""SELECT * FROM posts """)
    # posts = cur.fetchall()
    posts = db.query(models.Post).all()
    return posts


@router.get("/latest", response_model=schemas.Post)
def latest_posts(
    db: Session = Depends(get_db),
    get_current_user: int = Depends(oauth2.get_current_user),
):
    # cur.execute("""SELECT * FROM posts ORDER BY created_at DESC LIMIT 1""")
    # latest_post = cur.fetchone()

    latest_post = db.query(models.Post).order_by(models.Post.created_at.desc()).first()
    return latest_post


@router.get("/{id}", response_model=schemas.Post)
def get_post(
    id: int,
    db: Session = Depends(get_db),
    get_current_user: int = Depends(oauth2.get_current_user),
):
    # cur.execute("""SELECT * FROM posts WHERE id = (%s) """, (id,))
    # post = cur.fetchone()
    post = db.query(models.Post).filter(models.Post.id == id).first()

    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"post with id: {id} was not found",
        )
        # response.status_code = status.HTTP_404_NOT_FOUND
        # return {"message": f"post with id: {id} was not found"}

    return post


@router.post("/", status_code=status.HTTP_201_CREATED, response_model=schemas.Post)
def create_posts(
    post: schemas.PostCreate,
    db: Session = Depends(get_db),
    get_current_user: int = Depends(oauth2.get_current_user),
):
    try:
        # query = "INSERT INTO posts (title, content, published) VALUES (%s,%s,%s) RETURNING *"
        # cur.execute(query, (post.title, post.content, post.published))
        # new_post = cur.fetchone()
        # conn.commit()
        # print(post.model_dump())

        new_post = models.Post(
            **post.model_dump(),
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
    get_current_user: int = Depends(oauth2.get_current_user),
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

    if updated_query.first() == None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"post with id: {id} does not exist",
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
    get_current_user: int = Depends(oauth2.get_current_user),
):
    # cur.execute("""DELETE FROM posts WHERE id = %s RETURNING *""", (id,))
    # deleted_post = cur.fetchone()
    # conn.commit()

    deleted_post = db.query(models.Post).filter(models.Post.id == id).first()

    if deleted_post == None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"post with id: {id} does not exist",
        )

    db.delete(deleted_post)
    db.commit()

    return Response(status_code=status.HTTP_204_NO_CONTENT)
