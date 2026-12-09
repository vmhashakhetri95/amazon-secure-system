from fastapi import FastAPI
from routers.auth import router as auth_router
from routers.products import router as products_router
from routers.admin import router as admin_router
from fastapi.middleware.cors import CORSMiddleware
from routers.password_reset import router as password_reset_router


app=FastAPI(
    title="Amazon Secure Account Management",
    #description="Secure Customer, Seller and Admin APIs",
    version="1.0.0"
)

app.include_router(password_reset_router)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5500"],
    allow_credentials="True",
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(products_router)
app.include_router(admin_router)



app.include_router(auth_router)

@app.get("/")
def home():
    return {
        "message": "Welcome to Amazon Secure Account Management System"
    }

@app.get("/health")
def health():
    return{
        "status": "Application is running"
    }