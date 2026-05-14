from fastapi import WebSocket
from typing import List, Dict
import json

class ConnectionManager:
    def __init__(self):
        # Store active connections: request_identifier -> WebSocket
        self.active_connections: Dict[str, WebSocket] = {}

    async def connect(self, websocket: WebSocket, request_id: str):
        await websocket.accept()
        self.active_connections[request_id] = websocket

    def disconnect(self, request_id: str):
        if request_id in self.active_connections:
            del self.active_connections[request_id]

    async def send_status(self, request_id: str, status: str, message: str = None, result: dict = None):
        if request_id in self.active_connections:
            websocket = self.active_connections[request_id]
            data = {"status": status}
            if message:
                data["message"] = message
            if result:
                data["result"] = result
            
            try:
                await websocket.send_text(json.dumps(data))
            except Exception as e:
                print(f"Error sending message to {request_id}: {e}")
                self.disconnect(request_id)

manager = ConnectionManager()
