from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query

from jose import jwt, JWTError

from sqlalchemy.orm import Session

from database import SessionLocal

from models import User

from utils.token import SECRET_KEY, ALGORITHM


router = APIRouter()


class ConnectionManager:

    def __init__(self):

        self.active_connections = {}


    async def connect(self, user_id: int, websocket: WebSocket):

        await websocket.accept()

        self.active_connections[user_id] = websocket


    def disconnect(self, user_id: int):

        self.active_connections.pop(user_id, None)


    async def send_to_user(self, user_id: int, message: dict):

        websocket = self.active_connections.get(user_id)

        if websocket:

            await websocket.send_json(message)


    async def broadcast(self, message: dict):

        for websocket in list(self.active_connections.values()):

            await websocket.send_json(message)


manager = ConnectionManager()


@router.websocket("/ws/notifications")
async def websocket_endpoint(
    websocket: WebSocket,
    token: str = Query(...)
):

    db: Session = SessionLocal()

    try:

        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        user_id = int(payload.get("sub"))

        user = db.query(User).filter(
            User.id == user_id,
            User.is_active == True
        ).first()

        if not user:

            await websocket.close(code=1008)

            return

        await manager.connect(user.id, websocket)

        while True:

            await websocket.receive_text()

    except (JWTError, ValueError, TypeError):

        await websocket.close(code=1008)

    except WebSocketDisconnect:

        if "user_id" in locals():

            manager.disconnect(user_id)

    finally:

        db.close()