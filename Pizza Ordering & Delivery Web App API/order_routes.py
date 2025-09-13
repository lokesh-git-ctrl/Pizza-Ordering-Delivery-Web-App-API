from fastapi import APIRouter, HTTPException, status, Depends
from database import *
from fastapi.encoders import jsonable_encoder
from fastapi_jwt_auth import AuthJWT
from schemas import *
from bson import ObjectId
import json
from datetime import datetime

order_router = APIRouter(
    prefix = "/order",
    tags = ["Order Routes"]
)

@order_router.post('/place',status_code = status.HTTP_201_CREATED)
async def Place_Order(Authorize : AuthJWT = Depends()):

    try:

        Authorize.jwt_required()

    except Exception:

        raise HTTPException(
            status_code = status.HTTP_401_UNAUTHORIZED,
            detail = "Invalid Token"
        )

    user_id = Authorize.get_jwt_subject()

    cart_key = f"cart:{user_id}"

    cart_data = redis_client.hgetall(cart_key)

    if not cart_data:

        raise HTTPException(
            status_code = status.HTTP_400_BAD_REQUEST,
            detail = "Cart Is Empty"
        )

    items = []
    total_price = 0

    for field, qty_str in cart_data.items():

        product_id, size = field.split(":")
        product = await product_collection.find_one({"_id":ObjectId(product_id)})

        if not product:

            continue

        quantity = int(qty_str)
        subtotal = product["price"] * quantity
        total_price += subtotal

        items.append({
            "product_id":str(product["_id"]),
            "name":product["name"],
            "size":size,
            "quantity":quantity,
            "price":product["price"],
            "subtotal":subtotal
        })

    order_data = {
        "user_id":user_id,
        "items":items,
        "total_price":total_price,
        "status":"Pending",
        "created_at":datetime.utcnow().strftime("%Y-%m-%d")
    }

    result = await order_collection.insert_one(order_data)

    redis_client.delete(cart_key)

    return jsonable_encoder(order_data,custom_encoder={ObjectId:str})

@order_router.get("/my_orders")
async def Get_My_Orders(Authorize : AuthJWT = Depends()):

    try:

        Authorize.jwt_required()

    except Exception:

        raise HTTPException(
            status_code = status.HTTP_401_UNAUTHORIZED,
            detail = "Invalid Token"
        )

    user_id = Authorize.get_jwt_subject()

    result = await order_collection.find({"user_id":user_id}).to_list(length=None)

    if not result:

        raise HTTPException(
            status_code = status.HTTP_404_NOT_FOUND,
            detail = "Not Found"
        )

    return jsonable_encoder(result,custom_encoder={ObjectId:str})

@order_router.delete('/delete/orders/{order_id}')
async def Cancle_My_Order(
    order_id:str,
    Authorize:AuthJWT=Depends()):

    try:
        Authorize.jwt_required()
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid Token"
        )


    current_user = Authorize.get_jwt_subject()
    user = await users_collection.find_one({"email": current_user})
    if not user:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not authorized to perform this action"
        )

    data = await order_collection.delete_one({"_id":ObjectId(order_id)})

    if data.delete_count == 0:

        raise HTTPException(
            status_code = status.HTTP_404_NOT_FOUND,
            detail = "Not Found"
        )

    return {'detail':"Your Order Successfully Deleted"}


@order_router.get('/all/orders')
async def Get_All_Orders(Authorize:AuthJWT=Depends()):

    try:
        Authorize.jwt_required()
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid Token"
        )


    current_user = Authorize.get_jwt_subject()
    admin_user = await admin_collection.find_one({"email": current_user})
    if not admin_user or not admin_user.get("staff", False):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not authorized to perform this action"
        )

    data = await order_collection.find().to_list(length=None)

    if not data:

        raise HTTPException(
            status_code = status.HTTP_404_NOT_FOUND,
            detail = "Not Found"
        )

    return jsonable_encoder(data,cutom_encoder={ObjectId:str})

