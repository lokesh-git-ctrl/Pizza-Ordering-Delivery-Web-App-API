from fastapi import APIRouter, Depends, HTTPException, status
from database import *
from fastapi.encoders import jsonable_encoder
from bson import ObjectId
from datetime import datetime
from fastapi_jwt_auth import AuthJWT

delivery_assignment_router = APIRouter(
    prefix="/delivery_assignment",
    tags=["Delivery Assignment"]
)

# ✅ Assign order to a delivery boy
@delivery_assignment_router.post("/assign/{order_id}")
async def assign_order(order_id: str, Authorize: AuthJWT = Depends()):
    try:
        Authorize.jwt_required()
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid Token"
        )

    # Only admin can assign
    current_user = Authorize.get_jwt_subject()
    admin_user = await admin_collection.find_one({"email": current_user})
    if not admin_user or not admin_user.get("staff", False):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not authorized to perform this action"
        )

    # Check order exists
    try:
        order_obj_id = ObjectId(order_id)
    except:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid Order ID"
        )

    order = await order_collection.find_one({"_id": order_obj_id})
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )

    # Find free delivery boy
    delivery_boy = await delivery_boy_collection.find_one({"status": "FREE"})
    if not delivery_boy:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="No free delivery boy available"
        )

    # Assign order to delivery boy
    await delivery_boy_collection.update_one(
        {"_id": delivery_boy["_id"]},
        {"$set": {
            "status": "BUSY",
            "current_order_id": str(order["_id"]),
            "last_assigned_at": datetime.utcnow()
        }}
    )

    # Update order status
    await order_collection.update_one(
    {"_id": order_obj_id},
    {"$set": {
        "status": "On the way",
        "delivery_boy_id": str(delivery_boy["_id"]),
        "delivery_boy_name": delivery_boy["name"],       
        "delivery_boy_phone": delivery_boy["phone_number"] 
    }}
)
    return {"msg": f"Order {order_id} assigned to {delivery_boy['name']}"}


# ✅ Delivery boy marks order as delivered
@delivery_assignment_router.put("/complete/{order_id}")
async def complete_order(order_id: str, Authorize: AuthJWT = Depends()):
    try:
        Authorize.jwt_required()
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid Token"
        )

    current_user = Authorize.get_jwt_subject()
    delivery_boy = await delivery_boy_collection.find_one({"email": current_user})

    if not delivery_boy:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only delivery Person and Admin can complete orders"
        )

    try:
        order_obj_id = ObjectId(order_id)
    except:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid Order ID"
        )

    order = await order_collection.find_one({"_id": order_obj_id})
    if not order or order.get("delivery_boy_id") != str(delivery_boy["_id"]):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="This order is not assigned to you"
        )

    # Update order status to Delivered
    await order_collection.update_one(
        {"_id": order_obj_id},
        {"$set": {"status": "Delivered"}}
    )

    # Free the delivery boy
    await delivery_boy_collection.update_one(
        {"_id": delivery_boy["_id"]},
        {"$set": {"status": "FREE", "current_order_id": None}}
    )

    return {"msg": f"Order {order_id} marked as delivered"}
