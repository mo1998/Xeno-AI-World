import asyncio
import random
import socketio
import sys
import os
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

# Add parent directory to sys.path to allow importing from World
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from World.world import World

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

# Global state
elements = []
world = World(width=GRID_WIDTH, height=GRID_HEIGHT)

# Socket.IO setup
sio = socketio.AsyncServer(async_mode='asgi', cors_allowed_origins='*')
app = FastAPI()
socket_app = socketio.ASGIApp(sio, app)

# Background task to move elements and update world
async def update_simulation_task():
    last_update_time = asyncio.get_event_loop().time()
    while True:
        current_time = asyncio.get_event_loop().time()
        delta_time = current_time - last_update_time
        last_update_time = current_time

        if world.is_running:
            # Move autonomous elements
            for element in elements:
                element.move()
            
            # Update world (resources)
            world.update(delta_time)
            
        # Send current state to all clients
        await sio.emit('update', {
            "elements": [e.to_dict() for e in elements],
            "world": world.to_dict()
        })
        
        await asyncio.sleep(MOVE_INTERVAL)

@app.on_event("startup")
async def startup_event():
    global elements
    print("Initializing elements and world...")
    elements = [Element(i, COLOR_ELEMENTS[i]) for i in range(5)]
    asyncio.create_task(update_simulation_task())

# Endpoints for World Control
@app.post("/world/start")
async def start_world():
    world.start()
    return {"status": "started"}

@app.post("/world/pause")
async def pause_world():
    world.pause()
    return {"status": "paused"}

@app.post("/world/tile/add")
async def add_tile(x: int, y: int, name: str):
    world.add_static_tile(x, y, name)
    return {"status": "tile added"}

@app.post("/world/tile/remove")
async def remove_tile(name: str):
    world.remove_tile_by_name(name)
    return {"status": "tile removed"}

# Serve frontend
@app.get("/")
async def get():
    return FileResponse(os.path.join(os.path.dirname(__file__), 'static/index.html'))

# Static files for the frontend (CSS, JS)
app.mount("/static", StaticFiles(directory=os.path.join(os.path.dirname(__file__), "static")), name="static")

# Run uvicorn manually if needed
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(socket_app, host="0.0.0.0", port=8000)
