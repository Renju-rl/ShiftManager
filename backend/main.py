# from fastapi import FastAPI
# from fastapi.middleware.cors import CORSMiddleware
# from database import engine, Base
# import models
# from routers import auth_router, employee_router, shift_router
# from routers import leave_router, expense_router
# from fastapi.staticfiles import StaticFiles
# from routers import user_router
# # from routers import notification_router
# from routers import dashboard_router
# from websocket import router as websocket_router
# from routers.notification_router import router as notification_router




# # Create database tables
# Base.metadata.create_all(bind=engine)


# # Create FastAPI application
# app = FastAPI(
#     title="Employee Management System",
#     description="Employee Shift, Leave and Expense Management",
#     version="1.0"
# )


# # CORS
# app.add_middleware(
#     CORSMiddleware,

#     allow_origins=["http://localhost:5173"],

#     allow_credentials=True,

#     allow_methods=["*"],

#     allow_headers=["*"]
# )


# # Connect routers
# app.include_router(auth_router.router)
# app.include_router(employee_router.router)
# app.include_router(shift_router.router)
# app.include_router(leave_router.router)
# app.include_router(expense_router.router)
# app.include_router(user_router.router)
# # app.include_router(notification_router.router)
# app.include_router(dashboard_router.router)
# app.include_router(websocket_router)
# app.include_router(notification_router)

# @app.get("/")
# def home():

#     return {
#         "message": "Employee Management Backend Running Successfully!"
#     }

# # Serve uploaded receipts
# app.mount(
#     "/uploads",
#     StaticFiles(directory="uploads"),
#     name="uploads"
# )



from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from database import engine, Base
import models

from routers import (
    auth_router,
    employee_router,
    shift_router,
    leave_router,
    expense_router,
    user_router,
    dashboard_router
)

from routers.notification_router import router as notification_router
from websocket import router as websocket_router


# Create database tables
Base.metadata.create_all(bind=engine)


# Create FastAPI application
app = FastAPI(
    title="Employee Management System",
    description="Employee Shift, Leave and Expense Management",
    version="1.0"
)


# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


# Register routers
app.include_router(auth_router.router)
app.include_router(employee_router.router)
app.include_router(shift_router.router)
app.include_router(leave_router.router)
app.include_router(expense_router.router)
app.include_router(user_router.router)
app.include_router(dashboard_router.router)
app.include_router(notification_router)
app.include_router(websocket_router)


@app.get("/")
def home():
    return {
        "message": "Employee Management Backend Running Successfully!"
    }


# Serve uploaded receipts
app.mount(
    "/uploads",
    StaticFiles(directory="uploads"),
    name="uploads"
)