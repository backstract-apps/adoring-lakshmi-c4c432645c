from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse
import models, schemas
import boto3
import jwt
from datetime import datetime
import requests
import math
import os
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv


load_dotenv()


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res


async def get_submissions(request: Request, db: Session):

    query = db.query(models.Submissions)

    submissions_all = query.all()
    submissions_all = (
        [new_data.to_dict() for new_data in submissions_all]
        if submissions_all
        else submissions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"submissions_all": submissions_all},
    }
    return res


async def get_submissions_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Submissions)
    query = query.filter(and_(models.Submissions.id == id))

    submissions_one = query.first()

    submissions_one = (
        (
            submissions_one.to_dict()
            if hasattr(submissions_one, "to_dict")
            else vars(submissions_one)
        )
        if submissions_one
        else submissions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"submissions_one": submissions_one},
    }
    return res


async def post_submissions(
    request: Request,
    db: Session,
    raw_data: schemas.PostSubmissions,
):
    user_id: Union[int, float] = raw_data.user_id
    challenge_id: Union[int, float] = raw_data.challenge_id
    code_content: str = raw_data.code_content
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "status": status,
        "user_id": user_id,
        "challenge_id": challenge_id,
        "code_content": code_content,
        "created_at_dt": created_at_dt,
    }
    new_submissions = models.Submissions(**record_to_be_added)
    db.add(new_submissions)
    db.commit()
    db.refresh(new_submissions)
    submissions_inserted_record = new_submissions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"submissions_inserted_record": submissions_inserted_record},
    }
    return res


async def get_challenges(request: Request, db: Session):

    query = db.query(models.Challenges)

    challenges_all = query.all()
    challenges_all = (
        [new_data.to_dict() for new_data in challenges_all]
        if challenges_all
        else challenges_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"challenges_all": challenges_all},
    }
    return res


async def get_challenges_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Challenges)
    query = query.filter(and_(models.Challenges.id == id))

    challenges_one = query.first()

    challenges_one = (
        (
            challenges_one.to_dict()
            if hasattr(challenges_one, "to_dict")
            else vars(challenges_one)
        )
        if challenges_one
        else challenges_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"challenges_one": challenges_one},
    }
    return res


async def post_challenges(
    request: Request,
    db: Session,
    raw_data: schemas.PostChallenges,
):
    title: str = raw_data.title
    description: str = raw_data.description
    category: str = raw_data.category
    difficulty: str = raw_data.difficulty
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "title": title,
        "category": category,
        "difficulty": difficulty,
        "description": description,
        "created_at_dt": created_at_dt,
    }
    new_challenges = models.Challenges(**record_to_be_added)
    db.add(new_challenges)
    db.commit()
    db.refresh(new_challenges)
    challenges_inserted_record = new_challenges.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"challenges_inserted_record": challenges_inserted_record},
    }
    return res


async def get_profiles(request: Request, db: Session):

    query = db.query(models.Profiles)

    profiles_all = query.all()
    profiles_all = (
        [new_data.to_dict() for new_data in profiles_all]
        if profiles_all
        else profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_all": profiles_all},
    }
    return res


async def get_profiles_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    profiles_one = query.first()

    profiles_one = (
        (
            profiles_one.to_dict()
            if hasattr(profiles_one, "to_dict")
            else vars(profiles_one)
        )
        if profiles_one
        else profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_one": profiles_one},
    }
    return res


async def post_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    username: str = raw_data.username
    total_points: Union[int, float] = raw_data.total_points
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "username": username,
        "total_points": total_points,
        "created_at_dt": created_at_dt,
    }
    new_profiles = models.Profiles(**record_to_be_added)
    db.add(new_profiles)
    db.commit()
    db.refresh(new_profiles)
    profiles_inserted_record = new_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_inserted_record": profiles_inserted_record},
    }
    return res


async def put_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProfilesId,
):
    id: Union[int, float] = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    username: str = raw_data.username
    total_points: Union[int, float] = raw_data.total_points
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))
    profiles_edited_record = query.first()

    if profiles_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "username": username,
            "total_points": total_points,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(profiles_edited_record, key, value)

        db.commit()

        db.refresh(profiles_edited_record)

        profiles_edited_record = (
            profiles_edited_record.to_dict()
            if hasattr(profiles_edited_record, "to_dict")
            else vars(profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_edited_record": profiles_edited_record},
    }
    return res


async def delete_profiles_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        profiles_deleted = record_to_delete.to_dict()
    else:
        profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_deleted": profiles_deleted},
    }
    return res


async def get_users(request: Request, db: Session):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_users_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    role: str = raw_data.role
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "role": role,
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: Union[int, float] = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    role: str = raw_data.role
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "role": role,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def put_submissions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSubmissionsId,
):
    id: Union[int, float] = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    challenge_id: Union[int, float] = raw_data.challenge_id
    code_content: str = raw_data.code_content
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Submissions)
    query = query.filter(and_(models.Submissions.id == id))
    submissions_edited_record = query.first()

    if submissions_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "user_id": user_id,
            "challenge_id": challenge_id,
            "code_content": code_content,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(submissions_edited_record, key, value)

        db.commit()

        db.refresh(submissions_edited_record)

        submissions_edited_record = (
            submissions_edited_record.to_dict()
            if hasattr(submissions_edited_record, "to_dict")
            else vars(submissions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"submissions_edited_record": submissions_edited_record},
    }
    return res


async def delete_submissions_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Submissions)
    query = query.filter(and_(models.Submissions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        submissions_deleted = record_to_delete.to_dict()
    else:
        submissions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"submissions_deleted": submissions_deleted},
    }
    return res


async def get_comments(request: Request, db: Session):

    query = db.query(models.Comments)

    comments_all = query.all()
    comments_all = (
        [new_data.to_dict() for new_data in comments_all]
        if comments_all
        else comments_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"comments_all": comments_all},
    }
    return res


async def get_comments_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Comments)
    query = query.filter(and_(models.Comments.id == id))

    comments_one = query.first()

    comments_one = (
        (
            comments_one.to_dict()
            if hasattr(comments_one, "to_dict")
            else vars(comments_one)
        )
        if comments_one
        else comments_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"comments_one": comments_one},
    }
    return res


async def post_comments(
    request: Request,
    db: Session,
    raw_data: schemas.PostComments,
):
    user_id: Union[int, float] = raw_data.user_id
    challenge_id: Union[int, float] = raw_data.challenge_id
    content: str = raw_data.content
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "content": content,
        "user_id": user_id,
        "challenge_id": challenge_id,
        "created_at_dt": created_at_dt,
    }
    new_comments = models.Comments(**record_to_be_added)
    db.add(new_comments)
    db.commit()
    db.refresh(new_comments)
    comments_inserted_record = new_comments.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"comments_inserted_record": comments_inserted_record},
    }
    return res


async def put_comments_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCommentsId,
):
    id: Union[int, float] = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    challenge_id: Union[int, float] = raw_data.challenge_id
    content: str = raw_data.content
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Comments)
    query = query.filter(and_(models.Comments.id == id))
    comments_edited_record = query.first()

    if comments_edited_record:
        for key, value in {
            "id": id,
            "content": content,
            "user_id": user_id,
            "challenge_id": challenge_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(comments_edited_record, key, value)

        db.commit()

        db.refresh(comments_edited_record)

        comments_edited_record = (
            comments_edited_record.to_dict()
            if hasattr(comments_edited_record, "to_dict")
            else vars(comments_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"comments_edited_record": comments_edited_record},
    }
    return res


async def put_challenges_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutChallengesId,
):
    id: Union[int, float] = raw_data.id
    title: str = raw_data.title
    description: str = raw_data.description
    category: str = raw_data.category
    difficulty: str = raw_data.difficulty
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Challenges)
    query = query.filter(and_(models.Challenges.id == id))
    challenges_edited_record = query.first()

    if challenges_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "category": category,
            "difficulty": difficulty,
            "description": description,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(challenges_edited_record, key, value)

        db.commit()

        db.refresh(challenges_edited_record)

        challenges_edited_record = (
            challenges_edited_record.to_dict()
            if hasattr(challenges_edited_record, "to_dict")
            else vars(challenges_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"challenges_edited_record": challenges_edited_record},
    }
    return res


async def delete_challenges_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Challenges)
    query = query.filter(and_(models.Challenges.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        challenges_deleted = record_to_delete.to_dict()
    else:
        challenges_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"challenges_deleted": challenges_deleted},
    }
    return res


async def delete_comments_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Comments)
    query = query.filter(and_(models.Comments.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        comments_deleted = record_to_delete.to_dict()
    else:
        comments_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"comments_deleted": comments_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(request: Request, db: Session):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """QzpB16hNROY3KrRxEGK8RXZ8OznHwdO8T3d4ItOVQg0=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": user_profile},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request, db: Session
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJyYWh1bGthdGhheWF0MDAwQGdtYWlsLmNvbSIsICJ1c2VyX2lkIjogImU5OGJmZmVhMDlhZDQxOTliYTA3NzcyYjIxMWE3MDAzIiwgIm9yZ19pZCI6ICJOQSIsICJzdGF0ZSI6ICJzaWdudXAiLCAicm9sZV9uYW1lIjogIk5BIiwgInJvbGVfaWQiOiAiTkEiLCAicGxhbl9pZCI6ICIxMDEiLCAiYWNjb3VudF92ZXJpZmllZCI6ICIxIiwgImFjY291bnRfc3RhdHVzIjogIjAiLCAidXNlcl9uYW1lIjogIlJhaHVsS2F0aGF5YXQiLCAic2lnbnVwX3F1ZXN0aW9uIjogMywgInRva2VuX2xpbWl0IjogbnVsbCwgInRva2VuX3R5cGUiOiAiYWNjZXNzIiwgImV4cCI6IDE3NzU2NDA4OTMsICJleHBpcnlfdGltZSI6IDE3NzU2NDA4OTN9B5vS2VBZ0GoCAnntPN5kwyU-dToFzxkGcXIAISu7oxVcNS21WJAQgPL_6tdxvKu0tel8V71Wz876thtaF5pwBA",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://api-release.beemerbenzbentley.site/sigma/api/v1/sso/auth/google/login?collection_id=coll_7a79fb2d863644cf97533e20ea0964cd",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """QzpB16hNROY3KrRxEGK8RXZ8OznHwdO8T3d4ItOVQg0="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request, db: Session
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    record_to_be_added = {"email": user_identity, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """QzpB16hNROY3KrRxEGK8RXZ8OznHwdO8T3d4ItOVQg0="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res
