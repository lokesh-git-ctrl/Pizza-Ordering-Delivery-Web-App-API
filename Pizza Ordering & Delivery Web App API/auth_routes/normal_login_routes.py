from fastapi import APIRouter, status, HTTPException, Depends
from schemas import *
from database import *
from fastapi.encoders import jsonable_encoder
from bson import ObjectId
import bcrypt
from fastapi_jwt_auth import AuthJWT

auth_router = APIRouter(
    prefix='/auth',
    tags=['Normal Login Routes']
)

@auth_router.post('/create/user/',status_code=status.HTTP_201_CREATED)
async def Create_User(user:UserSignUp):

    existing_user = await users_collection.find_one({"email":user.email})

    if existing_user:

        raise HTTPException(
            status_code = status.HTTP_400_BAD_REQUEST,
            detail = 'This is User Already Exists'
        )

    hashed_password = bcrypt.hashpw(user.password.encode("utf-8"), bcrypt.gensalt())

    user_dict = {
        "email": user.email,
        "password": hashed_password.decode("utf-8"),  # Store as string
    }

    result = await users_collection.insert_one(user_dict)

    return jsonable_encoder(user_dict,custom_encoder={ObjectId:str})


@auth_router.post('/login/user/')
async def Login_User(user:LoginModel,Authorize : AuthJWT = Depends()):

    db_user = await users_collection.find_one({"email":user.email})

    if db_user and bcrypt.checkpw(user.password.encode("utf-8"), db_user["password"].encode("utf-8")):

        access_token = Authorize.create_access_token(subject=db_user['email'])
        refresh_token = Authorize.create_refresh_token(subject=db_user['email'])

        response = {
            "access_token":access_token,
            "refresh_token":refresh_token
        }

        return jsonable_encoder(response)

    else:

        raise HTTPException(
            status_code = status.HTTP_404_NOT_FOUND,
            detail = 'User Not Found'
        )

@auth_router.get('/all/users/')
async def Get_All_User(Authorize:AuthJWT = Depends()):

    try:

        Authorize.jwt_required()

    except Exception:

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail = "Invalid Token"
        )

    current_user = Authorize.get_jwt_subject()
    user = await admin_collection.find_one({"email":current_user})

    if not user:

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not authorized to perform this action"
        )

    all_user = await users_collection.find().to_list(length=None)

    return jsonable_encoder(all_user,custom_encoder={ObjectId:str})
    
@auth_router.delete('/delete/user/{user_id}')
async def Delete_User(
    user_id : str,
    Authorize : AuthJWT = Depends()):

    try:

        Authorize.jwt_required()

    except Exception:

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail = "Invalid Token"
        )

    current_user = Authorize.get_jwt_subject()
    admin_user = await admin_collection.find_one({'email':current_user})

    if not admin_user:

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

    delete_user = await users_collection.delete_one({"_id":obj_id})

    if delete_user.deleted_count == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Delivery Boy Not Found"
        )

    return {"msg": "User deleted successfully"}