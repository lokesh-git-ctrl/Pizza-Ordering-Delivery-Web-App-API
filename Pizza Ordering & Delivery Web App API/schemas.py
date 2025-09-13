from pydantic import BaseModel, EmailStr
from typing import Optional, List

class SuperUser(BaseModel):

    name : str
    email : EmailStr
    password: str
    staff : Optional[bool] = True

    class Config:
        orm_mode = True  
        schema_extra = {
            'example': {
                'name': 'lokesh',
                'email': 'megalalokeshsiva@gmail.com',
                'password': 'sivalokesh',

            }
        }

class LoginModel(BaseModel):

    email:str
    password:str

class Settings(BaseModel):

    authjwt_secret_key:str="*****"
    google_client_id: str = "..."
    google_client_secret: str = "****"
    google_redirect_uri: str = "http://localhost:8000/auth/google/callback"

class DeliveryBoy(BaseModel):
    name: str
    email: EmailStr
    phone_number: str
    age: int
    address: str
    role: Optional[str] = "delivery_boy"  # fixed: no comma
    status: Optional[str] = "FREE"        # FREE | BUSY
    current_order_id: Optional[str] = None

    class Config:
        orm_mode = True
        schema_extra = {
            "example": {
                "name": "Lokesh",
                "email": "megalalokesh@example.com",
                "phone_number": "1234567890",
                "age": 21,
                "address": "Chennai Anna Nagar East",
                "role": "delivery_boy",
                "status": "FREE",
                "current_order_id": None
            }
        }


class UserSignUp(BaseModel):

    email:str
    password:str
    role: str = "customer"
    auth_provider: str = "local"

    class Config:
        orm_mode = True  
        schema_extra = {
            'example': {
                'email': 'megalalokeshsiva@gmail.com',
                'password': 'sivalokesh',
            }
        }

class UserDetail(BaseModel):

    name:str
    phone_number:str
    street_address:str
    city:str
    state:str
    postal_code:int
    country:str

class CartItem(BaseModel):
    
    product_id : str
    quantity : int
    size : str

    class Config:

        orm_mode = True
        schema_extra = {
            "example":{
            "product_id":"****",
            "quantity":"***",
            "size":"***"
        }}

class CartResponseItem(BaseModel):

    product_id : str
    product_name : str
    price : float
    quantity : int
    subtotal : float
    size : str
    image : Optional[str]

class CartResponse(BaseModel):

    user_id : str
    items : List[CartResponseItem]
    total_items : int
    total_price : float

# class FeedbackSchema(BaseModel):

#     name: str
#     email: EmailStr
#     message: str

#     class Config:

#         orm_mode = True
#         schema_extra = {
#             "example":{
#                 "name": "***",
#                 "email": "***",
#                 "message": "***"
#             }
#         }