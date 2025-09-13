from fastapi import APIRouter, Form, status, HTTPException, Depends
from schemas import *
from database import *
from fastapi.encoders import jsonable_encoder
from bson import ObjectId
import bcrypt
from datetime import datetime
from fastapi_jwt_auth import AuthJWT

delivery_boy_router = APIRouter(
    prefix='/delivery_boy',
    tags=['Delivery Person Router']
)

@delivery_boy_router.post('/create/user/',status_code = status.HTTP_201_CREATED)
async def Create_User(user:DeliveryBoy):

    existing_user = await delivery_boy_collection.find_one({'email':user.email})

    if existing_user:

        raise HTTPException(
            status_code = status.HTTP_400_BAD_REQUEST,
            detail = 'This is User Already Exists'
        )

    user_dict = {
        "name": user.name,
        "email": user.email,
        "phone_number":user.phone_number,
        "age":user.age,
        "address":user.address,
        "role": user.role,
        "status":user.status
    }

    user_dict["join_date"] = datetime.utcnow().strftime("%Y-%m-%d")
    
    result = await delivery_boy_collection.insert_one(user_dict)

    return jsonable_encoder(user_dict,custom_encoder={ObjectId:str})

@delivery_boy_router.put('/update/user/{user_id}')
async def Update_Delivery_Boy(
    user_id:str,
    update_data:DeliveryBoy,
    Authorize:AuthJWT = Depends()):

    try:

        Authorize.jwt_required()

    except Exception:

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,  # ✅ Fixed here
            detail='Invalid Token'
        )

    current_user = Authorize.get_jwt_subject()
    admin_user = await admin_collection.find_one({"email":current_user})

    if not admin_user or not admin_user.get("staff",False):

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not authorized to perform this action"
        )

    try:

        obj_id = ObjectId(user_id)

    except Exception:

        raise HTTPException(
        status_code = status.HTTP_400_BAD_REQUEST,
        detail = 'Invalid User ID'
        )

    update_dict = update_data.dict()
    update_dict["join_date"] = datetime.utcnow().strftime("%Y-%m-%d")
    result = await delivery_boy_collection.update_one(
        {"_id":obj_id},
        {"$set":update_dict}
    )

    update_user = await delivery_boy_collection.find_one({"_id":obj_id})

    return jsonable_encoder(update_user,custom_encoder={ObjectId:str})

@delivery_boy_router.get('/all/delivery_boy/')
async def Get_All_User(Authorize : AuthJWT = Depends()):

    try:

        Authorize.jwt_required()

    except Exception:

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,  # ✅ Fixed here
            detail='Invalid Token'
        )

    current_user = Authorize.get_jwt_subject()
    admin_user = await admin_collection.find_one({'email':current_user})

    if not admin_user or not admin_user.get('staff',False):

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not authorized to perform this action"
        )

    all_user = await delivery_boy_collection.find().to_list(length=None)

    if not all_user:

        raise HTTPException(
            status_code = status.HTTP_404_NOT_FOUND,
            detail = 'No Delivery Boys Found'
        )

    return jsonable_encoder(all_user,custom_encoder = {ObjectId:str})

@delivery_boy_router.delete('/delete/delivery_boy/{user_id}')
async def Delete_Delivery_Boy(user_id:str,Authorize:AuthJWT=Depends()):

    try:

        Authorize.jwt_required()

    except Exception:

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,  # ✅ Fixed here
            detail='Invalid Token'
        )

    current_user = Authorize.get_jwt_subject()
    admin_user = await admin_collection.find_one({'email':current_user})

    if not admin_user or not admin_user.get('staff',False):

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not authorized to perform this action"
        )
    try:

        obj_id = ObjectId(user_id)

    except Exception:

        raise HTTPException(
        status_code = status.HTTP_400_BAD_REQUEST,
        detail = 'Invalid User ID'
        )
    
    result = await delivery_boy_collection.delete_one({"_id": obj_id})

    if result.deleted_count == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Delivery Boy Not Found"
        )

    return {"msg": "Delivery Boy deleted successfully"}

@delivery_boy_router.post('/login')
async def Login_For_Delivery_Person(
    email: EmailStr = Form(...),
    Authorize: AuthJWT = Depends()
):
    # Find user in DB
    user = await delivery_boy_collection.find_one({"email": email})
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Delivery boy not found")

    # Create tokens
    access_token = Authorize.create_access_token(subject=user['email'])
    refresh_token = Authorize.create_refresh_token(subject=user['email'])

    response = {
        "access_token": access_token,
        "refresh_token": refresh_token
    }

    return jsonable_encoder(response)
