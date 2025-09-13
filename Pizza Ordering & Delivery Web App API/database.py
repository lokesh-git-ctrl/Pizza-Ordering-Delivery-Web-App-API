from motor.motor_asyncio import AsyncIOMotorClient

MONGO_URL = "mongodb://localhost:27017"
client = AsyncIOMotorClient(MONGO_URL)

# Select DB
db = client["pizza_delivery"]

users_collection = db["users"]
user_detail_collection = db["user_detail"]
delivery_boy_collection = db["delivery_boy"]
admin_collection = db["admin"]
category_collection = db["category"]
product_collection = db["product"]
order_collection = db["order"]
backup_collection = db["backup"]
feedback_collection = db["feedbacks"]
print("✅ MongoDB connected successfully!")

# Redis connection

import redis

redis_client = redis.Redis(host="localhost", port=6379, db=0, decode_responses=True)


