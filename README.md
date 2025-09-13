🍕 Pizza Ordering & Delivery Web App API (FastAPI + MongoDB + Redis)

A scalable and secure backend system for a pizza delivery web application, built using FastAPI, MongoDB, and Redis.
It supports user, admin, and delivery boy management, cart & order processing, JWT authentication, Google OAuth login, email notifications, and automated Redis backups, ensuring efficient and reliable delivery operations.

🚀 Features

🔑 Authentication & Authorization – JWT-based login and role-based access control

👤 User Management – Separate modules for Admins, Delivery Boys, and Customers

🛒 Cart & Orders – Add to cart, manage items, place and track orders

🚚 Delivery Assignment – Assign & complete delivery tasks with status updates

📧 Email Notifications – Automated emails for order confirmation and feedback

🔗 Google OAuth Login – Social login integration for easy access

💾 Data Persistence – MongoDB as primary database and Redis caching

🔄 Redis Backup – Automatic backup of Redis cache to MongoDB

⚡ Fast & Scalable – Optimized backend for concurrent requests

🛠️ Tech Stack

Backend Framework: FastAPI

Database: MongoDB (Motor)

Cache: Redis

Authentication: JWT, Google OAuth

Email Service: FastAPI-Mail (SMTP with Gmail)

Task Scheduling: APScheduler (for Redis backup)

📌 Installation & Setup

Clone the repository

git clone https://github.com/your-username/pizza-delivery-backend.git
cd pizza-delivery-backend


Create and activate virtual environment

python -m venv .venv
source .venv/bin/activate   # On Linux/Mac
.venv\Scripts\activate      # On Windows


Install dependencies

pip install -r requirements.txt


Create a .env file in the root directory with:

EMAIL=your-email@gmail.com
PASS=your-app-password
JWT_SECRET=your-secret-key
MONGO_URI=mongodb://localhost:27017
REDIS_HOST=localhost
REDIS_PORT=6379


Run the server

uvicorn main:app --reload

📬 API Routes
🔑 Auth

POST /auth/create/user/ – Create user

POST /auth/login/user/ – User login

GET /auth/all/users/ – Get all users

DELETE /auth/delete/user/{user_id} – Delete user

👤 Admin

GET /admin/all/users/ – Get all users

POST /admin/create/user/ – Create admin user

POST /admin/login/user/ – Admin login

PUT /admin/update/admin/{user_id} – Update admin user

🚚 Delivery Boy

POST /delivery_boy/create/user/ – Create delivery boy

GET /delivery_boy/all/delivery_boy/ – Get all delivery boys

PUT /delivery_boy/update/user/{user_id} – Update delivery boy

DELETE /delivery_boy/delete/delivery_boy/{user_id} – Delete delivery boy

POST /delivery_boy/login – Delivery boy login

🛒 Cart

POST /cart/add/cart – Add to cart

GET /cart/view/cart – View cart

PUT /cart/increase/quantity – Increase item quantity

PUT /cart/decrease/quantity – Decrease item quantity

DELETE /cart/delete/item – Delete item from cart

📦 Orders

POST /order/place – Place order

GET /order/my_orders – Get my orders

DELETE /order/delete/orders/{order_id} – Cancel order

GET /order/all/orders – Get all orders

🚚 Delivery Assignment

POST /delivery_assignment/assign/{order_id} – Assign delivery

PUT /delivery_assignment/complete/{order_id} – Complete order

📧 Email

POST /send-email/ – Send email

📸 Screenshots / Demo (Optional)

Add API response screenshots or Postman collection here if you want.

📌 Future Enhancements

✅ Payment gateway integration (Stripe/PayPal)

✅ Real-time order tracking with WebSockets

✅ Admin dashboard with analytics

👨‍💻 Author

Lokesh – Backend Developer | Python & FastAPI Enthusiast

🔗 LinkedIn 
 | GitHub
