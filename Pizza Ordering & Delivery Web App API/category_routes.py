from fastapi import APIRouter, UploadFile, File, Form, HTTPException, status, Depends
from database import *
from fastapi.encoders import jsonable_encoder
from bson import ObjectId
import shutil
from fastapi_jwt_auth import AuthJWT
import os
from datetime import datetime
from schemas import *

category_router = APIRouter(
    prefix = "/category",
    tags = ["Category Routes"]
)

UPLOAD_DIR = "uploads/images"
os.makedirs(UPLOAD_DIR,exist_ok = True)

@category_router.post('/create/category/',status_code = status.HTTP_201_CREATED)
async def Create_Category(
    name : str = Form(...),
    description : str = Form(None),
    status : bool = Form(True),
    image : UploadFile = File(None),
    Authorize:AuthJWT = Depends()):

    try:

        Authorize.jwt_required()

    except Exception:

        raise HTTPException(
            status_code = status.HTTP_401_UNAUTHORIZED,
            detail = "Invaild Token"
        )

    current_user = Authorize.get_jwt_subject()
    admin_user = await admin_collection.find_one({"email":current_user})

    if not admin_user:

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not authorized to perform this action"
        )

    image_url = None
    
    if image:

        file_path = os.path.join(UPLOAD_DIR,image.filename)
        
        with open(file_path,"wb") as buffer:

            shutil.copyfileobj(image.file,buffer)

        image_url = f"/{file_path}"

        category_data = {
            "name":name,
            "description":description,
            "status":status,
            "image":image_url,
            "create_at":datetime.utcnow().strftime("%Y-%m-%d")
        }

        result = await category_collection.insert_one(category_data)

        return jsonable_encoder(category_data,custom_encoder = {ObjectId:str})

@category_router.get('/all/category/')
async def All_Category(Authorize:AuthJWT=Depends()):

    try:

        Authorize.jwt_required()

    except Exception:

        raise HTTPException(
            status_code = status.HTTP_401_UNAUTHORIZED,
            detail = "Invaild Token"
        )

    current_user = Authorize.get_jwt_subject()
    admin_user = await admin_collection.find_one({"email":current_user})

    if not admin_user:

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not authorized to perform this action"
        )

    all_data = await category_collection.find().to_list(length = None)

    if not all_data:

        raise HTTPException(
            status_code = status.HTTP_404_NOT_FOUND,
            detail = "Data Not Found"
        )

    return jsonable_encoder(all_data,custom_encoder={ObjectId:str})

@category_router.put("/update/category/{category_id}/")
async def Update_Category(
    category_id : str,
    name : str = Form(...),
    description : str = Form(None),
    status : bool = Form(True),
    image : UploadFile = File(None),
    Authorize:AuthJWT = Depends()):

    try:

        Authorize.jwt_required()

    except Exception:

        raise HTTPException(
            status_code = status.HTTP_401_UNAUTHORIZED,
            detail = "Invaild Token"
        )

    current_user = Authorize.get_jwt_subject()
    admin_user = await admin_collection.find_one({"email":current_user})

    if not admin_user:

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not authorized to perform this action"
        )

    image_url = None
    
    if image:

        file_path = os.path.join(UPLOAD_DIR,image.filename)
        
        with open(file_path,"wb") as buffer:

            shutil.copyfileobj(image.file,buffer)

        image_url = f"/{file_path}"

    update_date = {
         "name":name,
            "description":description,
            "status":status
    }
    update_data = {
    "name": name,
    "description": description,
    "status": status
    }

    if image_url:
        update_data["image"] = image_url
        update_data["created_at"] = datetime.utcnow().strftime("%Y-%m-%d")  # ✅ same field name

    result = await category_collection.update_one(
        {"_id":ObjectId(category_id)},
        {"$set":update_date}
    )

    if result.modified_count == 0:

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found or no changes made"
        )

    result = await category_collection.find_one({"_id":ObjectId(category_id)})

    return jsonable_encoder(result,custom_encoder={ObjectId:str})

@category_router.delete('/delete/category/{category_id}/')
async def Delete_Category(
    category_id:str,
    Authorize:AuthJWT=Depends()):

    try:

        Authorize.jwt_required()

    except Exception:

        raise HTTPException(
            status_code = status.HTTP_401_UNAUTHORIZED,
            detail = "Invaild Token"
        )

    current_user = Authorize.get_jwt_subject()
    admin_user = await admin_collection.find_one({"email":current_user})

    if not admin_user:

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not authorized to perform this action"
        )

    category_delete = await category_collection.delete_one({"_id":ObjectId(category_id)})

    product_delete = await product_collection.delete_one({"category_id":category_id})

    return {"detail":"Category Is Successfully Deleted"}