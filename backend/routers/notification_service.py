from fastapi import APIRouter, Depends, HTTPException
from bson import ObjectId
from datetime import datetime

from database import mongo_db
from models import User
from utils.token import get_current_user

router = APIRouter(
    prefix="/notifications",
    tags=["Notifications"]
)

notifications = mongo_db["notifications"]


# Employee views own notifications
@router.get("/my")
def get_my_notifications(
    current_user: User = Depends(get_current_user)
):
    records = list(
        notifications.find(
            {"user_id": current_user.id}
        ).sort("created_at", -1)
    )

    for item in records:
        item["id"] = str(item["_id"])
        del item["_id"]

    return records


# Mark notification as read
@router.put("/{notification_id}/read")
def mark_notification_read(
    notification_id: str,
    current_user: User = Depends(get_current_user)
):
    if not ObjectId.is_valid(notification_id):
        raise HTTPException(status_code=400, detail="Invalid notification ID")

    result = notifications.update_one(
        {
            "_id": ObjectId(notification_id),
            "user_id": current_user.id
        },
        {
            "$set": {"is_read": True}
        }
    )

    if result.matched_count == 0:
        raise HTTPException(
            status_code=404,
            detail="Notification not found"
        )

    return {"message": "Notification marked as read"}