from fastapi_mail import ConnectionConfig, FastMail, MessageSchema, MessageType
from pydantic import BaseModel, EmailStr
from starlette.responses import JSONResponse
from fastapi import HTTPException, status
from dotenv import dotenv_values
import logging
from fastapi import APIRouter, HTTPException, status, Depends
from database import *
from fastapi.encoders import jsonable_encoder
from fastapi_jwt_auth import AuthJWT
from schemas import *
from bson import ObjectId
import json
from datetime import datetime

admin_response=APIRouter(
    prefix="",
    tags=["Email Route"]
)

credentials = dotenv_values(".env")



class EmailSchema(BaseModel):
    email: EmailStr  # single email

class EmailContent(BaseModel):
    message: str
    subject: str

conf = ConnectionConfig(
    MAIL_USERNAME=credentials["EMAIL"],
    MAIL_PASSWORD=credentials["PASS"],
    MAIL_FROM=credentials["EMAIL"],
    MAIL_PORT=587,
    MAIL_SERVER="smtp.gmail.com",
    MAIL_STARTTLS=True,
    MAIL_SSL_TLS=False,
    USE_CREDENTIALS=True,
    VALIDATE_CERTS=False
)


@admin_response.post("/send-email/")
async def send_email(email_data: EmailSchema, content: EmailContent):
    # Check if user exists in MongoDB
    user = await users_collection.find_one({"email": email_data.email})
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User  email not found"
        )
    
    # Prepare email HTML content
    html = f"""
        <h3>Hello {user.get('name', 'User ')}</h3>
        <p>{content.message}</p>
        <br>
        <p>Best regards,<br>Your Pizza Delivery Team</p>
    """

    message = MessageSchema(
        subject=content.subject,
        recipients=[email_data.email],
        body=html,
        subtype=MessageType.html
    )

    fm = FastMail(conf)
    try:
        await fm.send_message(message)
        return JSONResponse(status_code=200, content={"message": "Email sent successfully"})
    except Exception as e:
        logging.error(f"Failed to send email: {e}")
        raise HTTPException(status_code=500, detail="Failed to send email")
