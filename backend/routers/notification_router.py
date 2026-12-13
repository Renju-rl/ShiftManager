from fastapi import APIRouter, Depends, HTTPException

from database import mongo_db

from models import User

from utils.token import get_current_user, get_current_manager

from bson import ObjectId


router = APIRouter(
    prefix="/notifications",
    tags=["Notification Management"]
)


notifications = mongo_db["notifications"]


# ==================================
# 1. VIEW MY NOTIFICATIONS
# ==================================

@router.get("/my")
def get_my_notifications(

    current_user: User = Depends(get_current_user)

):

    result = list(

        notifications.find({

            "user_id": current_user.id

        }).sort("created_at", -1)

    )

    for item in result:

        item["_id"] = str(item["_id"])

    return result


# ==================================
# 2. VIEW UNREAD NOTIFICATIONS
# ==================================

@router.get("/unread")
def get_unread_notifications(

    current_user: User = Depends(get_current_user)

):

    result = list(

        notifications.find({

            "user_id": current_user.id,

            "is_read": False

        }).sort("created_at", -1)

    )

    for item in result:

        item["_id"] = str(item["_id"])

    return result


# ==================================
# 3. MARK NOTIFICATION AS READ
# ==================================

@router.put("/{notification_id}/read")
def mark_as_read(

    notification_id: str,

    current_user: User = Depends(get_current_user)

):

    if not ObjectId.is_valid(notification_id):

        raise HTTPException(
            status_code=400,
            detail="Invalid notification ID"
        )

    result = notifications.update_one(

        {

            "_id": ObjectId(notification_id),

            "user_id": current_user.id

        },

        {

            "$set": {

                "is_read": True

            }

        }

    )

    if result.matched_count == 0:

        raise HTTPException(
            status_code=404,
            detail="Notification not found"
        )

    return {
        "message": "Notification marked as read"
    }


# ==================================
# 4. MARK ALL AS READ
# ==================================

@router.put("/read-all")
def mark_all_as_read(

    current_user: User = Depends(get_current_user)

):

    notifications.update_many(

        {

            "user_id": current_user.id,

            "is_read": False

        },

        {

            "$set": {

                "is_read": True

            }

        }

    )

    return {
        "message": "All notifications marked as read"
    }


# ==================================
# 5. MANAGER SEND NOTIFICATION
# ==================================

@router.post("/send")
def send_notification(

    user_id: int,

    title: str,

    message: str,

    notification_type: str,

    manager: User = Depends(get_current_manager)

):

    from datetime import datetime

    notification = {

        "user_id": user_id,

        "title": title,

        "message": message,

        "type": notification_type,

        "is_read": False,

        "created_at": datetime.utcnow()

    }

    notifications.insert_one(notification)

    return {
        "message": "Notification created successfully"
    }