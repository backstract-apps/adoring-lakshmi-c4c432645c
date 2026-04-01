

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-7a79fb2d863644cf97533e20ea0964cd-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3NzUwMzYwNTgsInAiOnsicm9hIjp7Im5zIjpbIjAxOWQ0ODY0LWE3MDEtNzYwMi04NDMzLWI2MzUyYmM0NGUwYiJdfSwicnciOnsibnMiOlsiMDE5ZDQ4NjQtYTcwMS03NjAyLTg0MzMtYjYzNTJiYzQ0ZTBiIl19fSwicmlkIjoiMWU5OWVjYzAtMmNlYS00OTIxLThjNDMtOWEwNDJmY2MwMWIzIn0.C7Tzev4ZjNpM_mw0rzT4dsWG0R2lA_8jL1SD92e0md4xt7iHgCZz4nY_dXQbpI3S67PMJMwGuG3EtjrAUQNZDQ",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

