from fastapi import APIRouter, HTTPException, status, Depends
from database import *
from fastapi.encoders import jsonable_encoder
from fastapi_jwt_auth import AuthJWT
from schemas import *
from bson import ObjectId
import json


cart_router = APIRouter(
    prefix = "/cart",
    tags = ["Cart Routes"]
)

@cart_router.post("/add/cart",status_code = status.HTTP_201_CREATED)
async def Add_To_Cart(item:CartItem,Authorize: AuthJWT = Depends()):

    try:

        Authorize.jwt_required()

    except Exception:

        raise HTTPException(
            status_code = status.HTTP_401_UNAUTHORIZED,
            detail = "Invaild Token"
        )

    user_id = Authorize.get_jwt_subject()

    product = await product_collection.find_one({"_id":ObjectId(item.product_id)})

    if not product:

        raise HTTPException(
            status_code = status.HTTP_404_NOT_FOUND,
            detail = "Product Not Found"
        )

    cart_key = f"cart:{user_id}"

    cart_field = f"{item.product_id}:{item.size}"

    cart_data = redis_client.hgetall(cart_key)

    if cart_field in cart_data:

        new_qty = int(cart_data[cart_field]) + int(item.quantity)
        redis_client.hset(cart_key, cart_field, new_qty)

    else:

        redis_client.hset(cart_key,cart_field,int(item.quantity))

    #redis_client.expire(cart_key,3600)

    response = {
        "message":"Item added to cart",
        "user_id":user_id,
        "product_id":item.product_id,
        "quantity":item.quantity,
        "size":item.size
    }

    return jsonable_encoder(response,custom_encoder={ObjectId:str})

@cart_router.get('/view/cart',response_model = CartResponse)
async def View_Cart(Authorize:AuthJWT=Depends()):

    try:

        Authorize.jwt_required()

    except Exception:

        raise HTTPException(
            status_code = status.HTTP_401_UNAUTHORIZED,
            detail = "Invaild Token"
        )

    user_id = Authorize.get_jwt_subject()

    cart_key = f"cart:{user_id}"

    cart_data = redis_client.hgetall(cart_key)

    if not cart_data:

        return {
            "user_id":user_id,
            "items":[],
            "total_items":0,
            "total_price":0
        }

    items = []
    total_price = 0
    total_items = 0

    for product_size_key, qty_str in cart_data.items():

        quantity = int(qty_str)

        try:

            product_id, size = product_size_key.split(":")

        except ValueError:

            continue

        product = await product_collection.find_one({"_id":ObjectId(product_id)})

        if not product:
            continue
        
        subtotal = product["price"] * quantity
        total_price += subtotal
        total_items += quantity

        items.append(
            CartResponseItem(
                product_id = str(product["_id"]),
                product_name = product["name"],
                price = product["price"],
                quantity = quantity,
                subtotal = subtotal,
                size = size,
                image = product.get("image")
            )
        )

    return CartResponse(
        user_id = user_id,
        items = items,
        total_items = total_items,
        total_price = total_price
    )

        
@cart_router.delete("/delete/item")
async def Delete_Item(
    product_id : str,
    Authorize : AuthJWT = Depends()):

    try:

        Authorize.jwt_required()

    except Exception:

        raise HTTPException(
            status_code = status.HTTP_401_UNAUTHORIZED,
            detail = "Invaild Token"
        )

    user_id = Authorize.get_jwt_subject()

    cart_key = f"cart:{user_id}"

    cart_data = redis_client.hgetall(cart_key)

    if not cart_data:

        raise HTTPException(
            status_code = status.HTTP_404_NOT_FOUND,
            detail = "Cart Is Empty"
        )

    remove_item = False

    for field, qty in cart_data.items():
        
        pid, size = field.split(":")

        if pid == product_id: 

            cart_field = f"{product_id}:{size}"
            
            redis_client.hdel(cart_key,cart_field)

            removed_item = True

    if not removed_item:

        raise HTTPException(
            status_code = status.HTTP_404_NOT_FOUND,
            detail = "Item Not Found"
        )

    return {"detail":"Item delete from cart"}


@cart_router.put("/increase/quantity")
async def Increase_Qauntity(
    product_id : str,
    size : str,
    quantity : int,
    Authorize : AuthJWT = Depends()):

    try:

        Authorize.jwt_required()

    except Exception:

        raise HTTPException(
            status_code = status.HTTP_401_UNAUTHORIZED,
            detail = "Invaild Token"
        )

    user_id = Authorize.get_jwt_subject()

    cart_key = f"cart:{user_id}"

    cart_field = f"{product_id}:{size}"

    current_qty = redis_client.hget(cart_key,cart_field)

    if not current_qty:

        raise HTTPException(
            status_code = status.HTTP_404_NOT_FOUND,
            detail = "Item Not Found"
        )

    new_qty = int(current_qty) + quantity

    if new_qty <= 0:

        redis_client.hdel(cart_key,cart_field)
        
        return {"detail":"Item removed from cart"}

    redis_client.hset(cart_key, cart_field, new_qty)

    return {"detail":"Quantity Updated", "product_id": product_id, "size": size, "new_quantity": new_qty}

@cart_router.put("/decrease/quantity")
async def Decrease_Qauntity(
    product_id : str,
    size : str,
    quantity : int,
    Authorize : AuthJWT = Depends()):

    try:

        Authorize.jwt_required()

    except Exception:

        raise HTTPException(
            status_code = status.HTTP_401_UNAUTHORIZED,
            detail = "Invaild Token"
        )

    user_id = Authorize.get_jwt_subject()

    cart_key = f"cart:{user_id}"

    cart_field = f"{product_id}:{size}"

    current_qty = redis_client.hget(cart_key,cart_field)

    if not current_qty:

        raise HTTPException(
            status_code = status.HTTP_404_NOT_FOUND,
            detail = "Item Not Found"
        )

    new_qty = int(current_qty) - quantity

    if new_qty <= 0:

        redis_client.hdel(cart_key,cart_field)
        
        return {"detail":"Item removed from cart"}

    redis_client.hset(cart_key, cart_field, new_qty)

    return {"detail":"Quantity Updated", "product_id": product_id, "size": size, "new_quantity": new_qty}


