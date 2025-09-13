from fastapi import FastAPI
from auth_routes.admin_routes import admin_router   
from auth_routes.delivery_boy_routes import delivery_boy_router
from auth_routes.google_routes import google_router
from auth_routes.normal_login_routes import auth_router
from category_routes import category_router
from product_routes import product_router
from cart_routes import cart_router
from order_routes import order_router
from admin import admin_response

from delivery_assignment_routes import delivery_assignment_router 
from auth_routes.user_detail_routes import user_detail_router
from schemas import *
#Backup Function
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from datetime import datetime
from database import *
import uvicorn

import inspect, re
from fastapi import FastAPI
from fastapi.routing import APIRoute
from fastapi.openapi.utils import get_openapi
from fastapi_jwt_auth import AuthJWT

# from fastapi_mail import ConnectionConfig, FastMail, MessageSchema, MessageType
# from pydantic import BaseModel, EmailStr
# from starlette.responses import JSONResponse
# from dotenv import dotenv_values
# import logging

# credentials = dotenv_values(".env")

app = FastAPI()

# 📌 Pydantic schemas
# class EmailSchema(BaseModel):
#     email: List[EmailStr]

# class EmailContent(BaseModel):
#     message: str
#     subject: str

# # 📌 Email Config (Gmail TLS)
# conf = ConnectionConfig(
#     MAIL_USERNAME=credentials["EMAIL"],
#     MAIL_PASSWORD=credentials["PASS"],
#     MAIL_FROM=credentials["EMAIL"],
#     MAIL_PORT=587,
#     MAIL_SERVER="smtp.gmail.com",
#     MAIL_STARTTLS=True,
#     MAIL_SSL_TLS=False,
#     USE_CREDENTIALS=True,
#     VALIDATE_CERTS=False
# )

def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema

    openapi_schema = get_openapi(
        title = "Pizza Ordering Web Application API",
        version = "1.0",
        description = "A RESTful API for pizza ordering, including authentication, products, cart, orders, and delivery management.",
        routes = app.routes
    )

    openapi_schema["components"]["securitySchemes"] = {
        "Bearer Auth": {
            "type": "apiKey",
            "in": "header",
            "name": "Authorization",
            "description": "Enter: **'Bearer <JWT>'**, where JWT is the access token"
        }
    }


    # Get all routes where jwt_optional() or jwt_required
    api_router = [route for route in app.routes if isinstance(route, APIRoute)]

    for route in api_router:
        path = getattr(route, "path")
        endpoint = getattr(route,"endpoint")
        methods = [method.lower() for method in getattr(route, "methods")]

        for method in methods:
            # access_token
            if (
                re.search("jwt_required", inspect.getsource(endpoint)) or
                re.search("fresh_jwt_required", inspect.getsource(endpoint)) or
                re.search("jwt_optional", inspect.getsource(endpoint))
            ):
                openapi_schema["paths"][path][method]["security"] = [
                    {
                        "Bearer Auth": []
                    }
                ]

    app.openapi_schema = openapi_schema
    return app.openapi_schema


app.openapi = custom_openapi


@AuthJWT.load_config
def get_config():
    return Settings()


# @app.post("/feedback/{email}")
# async def send_feedback(email:str,content: EmailContent):

#     try:
        
#         user = await users_collection.find_one({"email":email})
    
#         if not user:

#             raise HTTPException(
#                 status_code = status.HTTP_404_NOT_FOUND,
#                 detail = "User Mail Not Found"
#             )

#         # ✅ Prepare email body
#         html = f"""
#             <h5>Loki Business LTD</h5> 
#             <br>
#             <p>{content.message}</p>
#             <br>
#             <h6>Best Regards</h6>
#             <h6>Loki Business LTD</h6>
#             """

#         # ✅ Send email to admin
#         message = MessageSchema(
#             subject=content.subject,
#             recipients=supplier_email,
#             body=html,
#             subtype=MessageType.html
#         )

#         fm = FastMail(conf)
#         await fm.send_message(message)

#         return JSONResponse(status_code=200, content={"message": "Feedback sent successfully!"})

#     except Exception as e:
#         logging.error(f"Feedback sending failed: {str(e)}")
#         raise HTTPException(status_code=500, detail=f"Feedback sending failed: {str(e)}")

app.include_router(admin_router)
app.include_router(delivery_boy_router)
app.include_router(google_router)
app.include_router(auth_router)
app.include_router(user_detail_router)
app.include_router(category_router)
app.include_router(product_router)
app.include_router(cart_router)
app.include_router(order_router)
app.include_router(delivery_assignment_router)
app.include_router(admin_response)
# 🔹 Create scheduler
scheduler = AsyncIOScheduler()

# 🔹 Job: Redis → Mongo backup
@scheduler.scheduled_job("interval", minutes=1)
async def backup_redis_to_mongo():

    for key in redis_client.keys("cart:*"):
        cart_data = redis_client.hgetall(key)

        backup_doc = {
            "cart_key": key.decode(),
            "cart_data": {k: v for k, v in cart_data.items()},
            "backup_time": datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
        }

        await backup_collection.insert_one(backup_doc)
        print("✅ Backup done:", backup_doc["backup_time"])

# 🔹 Start scheduler automatically with FastAPI
@app.on_event("startup")
async def start_scheduler():
    scheduler.start()
    print("Scheduler started ✅")

@app.on_event("shutdown")
async def shutdown_event():
    scheduler.shutdown()
    print("Scheduler stopped ❌")

if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)

#Restore Form MongoDB

@scheduler.scheduled_job("interval", minutes=5)
async def restore_from_mongo():
    last_backup = await backup_collection.find_one(sort=[("backup_time", -1)])
    if last_backup:
        cart_key = last_backup["cart_key"]
        cart_data = last_backup["cart_data"]

        for field, value in cart_data.items():
            redis_client.hset(cart_key, field, value)

        print("♻️ Redis restored from Mongo:", cart_key)


