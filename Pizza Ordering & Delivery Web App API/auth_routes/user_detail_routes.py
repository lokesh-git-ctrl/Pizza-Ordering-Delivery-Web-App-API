from fastapi import APIRouter, Form,status, HTTPException, Depends
from schemas import *
from database import *
from fastapi.encoders import jsonable_encoder
from bson import ObjectId
from fastapi_jwt_auth import AuthJWT

user_detail_router = APIRouter(
    prefix = "/user_detail",
    tags = ["User Detail Routes"]
)

@user_detail_router.post('/create',status_code = status.HTTP_201_CREATED)
async def User_Detail(user:UserDetail,Authorize:AuthJWT=Depends()):

    try:

        Authorize.jwt_required()

    except Exception:

        raise HTTPException(
            status_code = status.HTTP_401_UNAUTHORIZED,
            detail = "Invaild Token"
        )

    user_id = Authorize.get_jwt_subject()

    user_data = {
        "name":user.name,
        "email":user_id,
        "phone_number":user.phone_number,
        "street_address":user.street_address,
        "city":user.city,
        "state":user.state,
        "postal_code":user.postal_code,
        "country":user.country
    }

    result = await  user_detail_collection.insert_one(user_data)

    return jsonable_encoder(user_data,custom_encoder={ObjectId:str})

@user_detail_router.put('/all/user')
async def All_User_Detail(
    user:UserDetail,
    Authorize:AuthJWT=Depends()):

    try:

        Authorize.jwt_required()

    except Exception:

        raise HTTPException(
            status_code = status.HTTP_401_UNAUTHORIZED,
            detail = "Invaild Token"
        )

    user_id = Authorize.get_jwt_subject()

    update_data = {
        "name":user.name,
        "email":user_id,
        "phone_number":user.phone_number,
        "street_address":user.street_address,
        "city":user.city,
        "state":user.state,
        "postal_code":user.postal_code,
        "country":user.country
    }

    result = await user_detail_collection.update_one(
        {"email":"user_id"},
        {"$set":update_data})

    if result.modified_count == 0:

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User Detail Not Found"
        )

    return jsonable_encoder(update_data,custom_encoder={ObjectId:str})

@user_detail_router.get('/specific/user_detail')
async def Get_User_Detail(
    Authorize:AuthJWT=Depends()):

    try:

        Authorize.jwt_required()

    except Exception:

        raise HTTPException(
            status_code = status.HTTP_401_UNAUTHORIZED,
            detail = "Invaild Token"
        )

    user_id = Authorize.get_jwt_subject()

    result = await user_detail_collection.find_one({"email":user_id})

    if not result:

        raise HTTPException(
            status_code = status.HTTP_404_NOT_FOUND,
            detail = "User Detail Not Found"
        )

    return jsonable_encoder(result,custom_encoder={ObjectId:str})

@user_detail_router.delete('/detail/user_detail')
async def Detail_User_Detail(Authorize:AuthJWT=Depends()):

    try:

        Authorize.jwt_required()

    except Exception:

        raise HTTPException(
            status_code = status.HTTP_401_UNAUTHORIZED,
            detail = "Invaild Token"
        )

    user_id = Authorize.get_jwt_subject()

    result = await user_detail_collection.delete_one({"email":user_id})

    if result.deleted_count == 0:

        raise HTTPException(
            status_code = status.HTTP_404_NOT_FOUND,
            detail = "User Detail Not Found"
        )

    return {"detail":"User Detail Deleted Successfully"}
