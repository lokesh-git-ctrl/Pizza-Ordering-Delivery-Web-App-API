from fastapi import APIRouter, status, HTTPException, Depends
from schemas import *
from database import *
from fastapi.encoders import jsonable_encoder
from bson import ObjectId
import bcrypt
from fastapi_jwt_auth import AuthJWT

admin_router = APIRouter(
    prefix='/admin',
    tags=['Admin Router']
)

@admin_router.get('/all/users/')
async def Get_All_User(Authorize : AuthJWT = Depends()):

    try:

        Authorize.jwt_required()

    except Exception:

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,  # ✅ Fixed here
            detail='Invalid Token'
        )

    all_user = await admin_collection.find().to_list(length=None)

    if not all_user:

        raise HTTPException(
            status_code = status.HTTP_404_NOT_FOUND,
            detail = 'No Admin Found'
        )

    return jsonable_encoder(all_user,custom_encoder = {ObjectId:str})

@admin_router.post('/create/user/',status_code = status.HTTP_201_CREATED)
async def Create_User(user:SuperUser):

    existing_user = await admin_collection.find_one({'email':user.email})

    if existing_user:

        raise HTTPException(
            status_code = status.HTTP_400_BAD_REQUEST,
            detail = 'This is User Already Exists'
        )

    hashed_password = bcrypt.hashpw(user.password.encode("utf-8"), bcrypt.gensalt())

    user_dict = {
        "username": user.name,
        "email": user.email,
        "password": hashed_password.decode("utf-8"),  # Store as string
        "staff": user.staff
    }

    result = await admin_collection.insert_one(user_dict)

    return jsonable_encoder(user_dict,custom_encoder={ObjectId:str})

@admin_router.post('/login/user/')
async def Login_User(user:LoginModel,Authorize:AuthJWT = Depends()):

    db_user = await admin_collection.find_one({'email':user.email})
    
    if db_user and bcrypt.checkpw(user.password.encode("utf-8"), db_user["password"].encode("utf-8")):

        access_token = Authorize.create_access_token(subject=db_user['email'])
        refresh_token = Authorize.create_refresh_token(subject=db_user['email'])

        response = {
            'access_token':access_token,
            'refresh_token':refresh_token
        }

        return jsonable_encoder(response)

    raise HTTPException(
        status_code = status.HTTP_400_BAD_REQUEST,
        detail = 'Invalid Email or Password'
    )

@admin_router.put('/update/admin/{user_id}')
async def Update_User(
    user_id : str,
    update_data:SuperUser,
    Authorize:AuthJWT = Depends()):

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

    update_dict = update_data.dict()

    hashed_password = bcrypt.hashpw(update_data.password.encode("utf-8"), bcrypt.gensalt())
    
    update_dict["password"] = hashed_password.decode("utf-8")
   
    result = await admin_collection.update_one(
        {"_id":obj_id},
        {"$set":update_dict}
    )

    if result.modified_count == 0:

        raise HTTPException(
            status_code = status.HTTP_NOT_FOUND,
            detail = "User Not Found"
        )

    update_user = await admin_collection.find_one({"_id":obj_id})

    return jsonable_encoder(update_user,custom_encoder = {ObjectId:str})