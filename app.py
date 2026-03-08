import asyncio
import random
import socketio
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import os

# Grid Constants
GRID_WIDTH = 36
GRID_HEIGHT = 18
MOVE_INTERVAL = 1.0  # 1 second

# Colors for 5 elements
COLOR_ELEMENTS = [
    "#FF6464",  # Reddish
    "#64FF64",  # Greenish
    "#6464FF",  # Bluish
    "#FFFF64",  # Yellowish
    "#FF64FF",  # Magenta
]

class Element:
    def __init__(self, element_id, color):
        self.id = element_id
        self.x = random.randint(0, GRID_WIDTH - 1)
        self.y = random.randint(0, GRID_HEIGHT - 1)
        self.color = color

    def move(self):
        direction = random.choice(['up', 'down', 'left', 'right'])
        if direction == 'up' and self.y > 0:
            self.y -= 1
        elif direction == 'down' and self.y < GRID_HEIGHT - 1:
            self.y += 1
        elif direction == 'left' and self.x > 0:
            self.x -= 1
        elif direction == 'right' and self.x < GRID_WIDTH - 1:
            self.x += 1

    def to_dict(self):
        return {"id": self.id, "x": self.x, "y": self.y, "color": self.color}

# Global elements list
elements = []

# Socket.IO setup
sio = socketio.AsyncServer(async_mode='asgi', cors_allowed_origins='*')
app = FastAPI()
socket_app = socketio.ASGIApp(sio, app)

# Background task to move elements
async def move_elements_task():
    while True:
        if not elements:
            await asyncio.sleep(0.1)
            continue
            
        for element in elements:
            element.move()
            
        # Send current state to all clients
        await sio.emit('update', [e.to_dict() for e in elements])
        await asyncio.sleep(MOVE_INTERVAL)

@app.on_event("startup")
async def startup_event():
    global elements
    print("Initializing 5 elements...")
    elements = [Element(i, COLOR_ELEMENTS[i]) for i in range(5)]
    for e in elements:
        print(f"Element {e.id} at ({e.x}, {e.y}) with color {e.color}")
    asyncio.create_task(move_elements_task())

# Serve frontend
@app.get("/")
async def get():
    return FileResponse('static/index.html')

# Static files for the frontend (CSS, JS)
if not os.path.exists('static'):
    os.makedirs('static')

# Run uvicorn manually if needed
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(socket_app, host="0.0.0.0", port=8000)
