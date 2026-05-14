from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from app.services.manager import manager

router = APIRouter()

@router.websocket("/stream_response/{requestIdentifier}")
async def websocket_endpoint(websocket: WebSocket, requestIdentifier: str):
    await manager.connect(websocket, requestIdentifier)
    try:
        while True:
            # Keep connection alive, maybe wait for client messages if needed
            # For now, we just listen but don't expect much input from client
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(requestIdentifier)
