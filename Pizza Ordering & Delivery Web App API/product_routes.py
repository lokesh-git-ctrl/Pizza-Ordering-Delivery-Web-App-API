from fastapi import APIRouter, UploadFile, File, Form, HTTPException, status, Depends
from database import *
from fastapi.encoders import jsonable_encoder
from bson import ObjectId
import os,shutil
from datetime import datetime
from fastapi_jwt_auth import AuthJWT
from typing import List

product_router = APIRouter(
    prefix = "/product",
    tags = ["Product Routes"]
)

UPLOAD_DIR = 'uploads/images'
os.makedirs(UPLOAD_DIR,exist_ok = True)

@product_router.post('/create/product/',status_code = status.HTTP_201_CREATED)
async def Create_Product(
    category_id : str = Form(...),
    name : str = Form(...),
    price : float = Form(...),
    available : bool = Form(True),
    description : str = Form(None),
    sizes: List[str] = Form(["Small","Medium","Large"]), 
    image : UploadFile = File(None),
    Authorize : AuthJWT = Depends()):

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

    product_data = {
        "name": name,
        "description": description,
        "price": price,
        "category_id": category_id,   
        "available": available,
        "sizes": sizes,
        "image": image_url,
        "created_at": datetime.utcnow().strftime("%Y-%m-%d")
    }

    result = await product_collection.insert_one(product_data)
    new_product = await product_collection.find_one({"_id":result.inserted_id})

    return jsonable_encoder(new_product,custom_encoder = {ObjectId:str})

@product_router.get('/all/product/{category_id}/')
async def Get_Specific_Product(
    category_id:str,
    Authorize : AuthJWT = Depends()):

    try:

        Authorize.jwt_required()

    except Exception:

        raise HTTPException(
            status_code = status.HTTP_401_UNAUTHORIZED,
            detail = "Invaild Token"
        )
   
    selected_product = await product_collection.find_one({"category_id":category_id})

    if not selected_product:

        raise HTTPException(
            status_code = status.HTTP_404_NOT_FOUND,
            detail = "Product Not Found"
        )

    return jsonable_encoder(selected_product,custom_encoder={ObjectId:str})

@product_router.put('/update/product/{product_id}/')
async def Update_Product(
    product_id : str,
    name : str = Form(...),
    price : float = Form(...),
    available : bool = Form(True),
    description : str = Form(None),
    image : UploadFile = File(None),
    Authorize : AuthJWT = Depends()):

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

    product_data = {
        "name": name,
        "description": description,
        "price": price,
        "category_id": category_id,   
        "available": available,
        "image": image_url,
        "created_at": datetime.utcnow().strftime("%Y-%m-%d")
    }

    result = await product_collection.update_one(
        {"_id":ObjectId(product_id)},
        {"$set":product_data}
    )

    if result.modified_count == 0:

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found or no changes made"
        )

    product = await product_collection.find_one({"_id":ObjectId(product_id)})

    return jsonable_encoder(product,custom_encoder={ObjectId:str})

@product_router.delete('/delete/product/{product_id}/')
async def Update_Product(
    product_id : str,
     Authorize : AuthJWT = Depends()):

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

    delete_product = await product_collection.delete_one({"_id":ObjectId(product_id)})

    if delete_product.deleted_count == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product Not Found"
        ) 

    return {"detail":"Product Successfully Deleted"}

@product_router.get('/all/product/')
async def All_Product(
    Authorize : AuthJWT = Depends()):

    try:

        Authorize.jwt_required()

    except Exception:

        raise HTTPException(
            status_code = status.HTTP_401_UNAUTHORIZED,
            detail = "Invaild Token"
        )

    selected_product = await product_collection.find().to_list(length=None)

    if not selected_product:

        raise HTTPException(
            status_code = status.HTTP_404_NOT_FOUND,
            detail = "Product Not Found"
        )

    return jsonable_encoder(selected_product,custom_encoder={ObjectId:str})