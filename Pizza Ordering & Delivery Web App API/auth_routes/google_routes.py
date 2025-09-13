from fastapi import APIRouter, Depends
from pydantic import BaseModel, EmailStr
from motor.motor_asyncio import AsyncIOMotorClient
from google.oauth2 import id_token
from google.auth.transport import requests as grequests
from fastapi_jwt_auth import AuthJWT
import httpx
from schemas import Settings
from database import *

settings = Settings()
google_router = APIRouter(
    prefix='/auth',
    tags=['Google Login Routes']
)


@google_router.get("/google/login")
async def google_login():
    base_url = "https://accounts.google.com/o/oauth2/v2/auth"
    scope = "openid email profile"
    auth_url = (
        f"{base_url}?client_id={settings.google_client_id}"
        f"&redirect_uri={settings.google_redirect_uri}"
        f"&response_type=code&scope={scope}"
    )
    return {"auth_url": auth_url}


@google_router.get("/google/callback")
async def google_callback(code: str, Authorize: AuthJWT = Depends()):
    async with httpx.AsyncClient() as client:
        resp = await client.post(
            "https://oauth2.googleapis.com/token",
            data={
                "code": code,
                "client_id": settings.google_client_id,
                "client_secret": settings.google_client_secret,
                "redirect_uri": settings.google_redirect_uri,
                "grant_type": "authorization_code",
            },
            headers={"Content-Type": "application/x-www-form-urlencoded"},
        )

    tokens = resp.json()
    id_tok = tokens.get("id_token")

    # verify Google token
    idinfo = id_token.verify_oauth2_token(
        id_tok, grequests.Request(), settings.google_client_id
    )

    email = idinfo["email"]
    name = idinfo.get("name")
    sub = idinfo["sub"]   # Google unique user id

    # check user in MongoDB
    user = await users_collection.find_one({"email": email})
    if not user:
        new_user = {
            "email": email,
            "google_id": sub,
            "role": "customer",
            "auth_provider": "google",
        }
        result = await users_collection.insert_one(new_user)
        user = await users_collection.find_one({"_id": result.inserted_id})

    else:

        raise HTTPException(
            status_code = status.HTTP_400_BAD_REQUEST,
            detail = 'This is User Already Exists'
        )

    # JWT generate
    subject = str(user.get("email"))
    access_token = Authorize.create_access_token(subject=subject)
    refresh_token = Authorize.create_refresh_token(subject=subject)

    return {
        "access": access_token,
        "refresh": refresh_token,
        "user": {
            "email": user["email"],
            "role": user.get("role"),
            "auth_provider": user.get("auth_provider")
        }
    }
