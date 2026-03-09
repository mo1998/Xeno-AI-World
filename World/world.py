import json
import os

class World:
    def __init__(self, width=36, height=18):
        self.width = width
        self.height = height
        self.tiles = {}  # Format: "x,y" -> {"name": "name", "type": "static" or "entity"}
        self.resources = {"energy": 0}
        self.production_rate = 1.0  # Resources per second
        self.is_running = False
        
        # Determine save path relative to this file
        self.save_path = os.path.join(os.path.dirname(__file__), "world_state.json")
        self.load()

    def add_static_tile(self, x, y, name):
        """Adds a static tile at the specified coordinates."""
        if 0 <= x < self.width and 0 <= y < self.height:
            self.tiles[f"{x},{y}"] = {"name": name, "type": "static"}
            self.save()

    def remove_tile_by_name(self, name):
        """Removes all tiles that match the given entity name."""
        keys_to_remove = [k for k, v in self.tiles.items() if v["name"] == name]
        for k in keys_to_remove:
            del self.tiles[k]
        if keys_to_remove:
            self.save()

    def start(self):
        """Starts the world simulation."""
        self.is_running = True
        self.save()

    def pause(self):
        """Pauses the world simulation."""
        self.is_running = False
        self.save()

    def update(self, delta_time):
        """Generates resources based on production rate and delta time."""
        if self.is_running:
            self.resources["energy"] += self.production_rate * delta_time
            # We don't save on every frame to avoid performance issues
            return True
        return False

    def save(self):
        """Persists the current world state to a JSON file."""
        state = {
            "tiles": self.tiles,
            "resources": self.resources,
            "production_rate": self.production_rate,
            "is_running": self.is_running
        }
        try:
            with open(self.save_path, 'w') as f:
                json.dump(state, f, indent=4)
        except Exception as e:
            print(f"Failed to save world state: {e}")

    def load(self):
        """Loads the world state from a JSON file if it exists."""
        if os.path.exists(self.save_path):
            try:
                with open(self.save_path, 'r') as f:
                    state = json.load(f)
                    self.tiles = state.get("tiles", {})
                    self.resources = state.get("resources", {"energy": 0})
                    self.production_rate = state.get("production_rate", 1.0)
                    self.is_running = state.get("is_running", False)
            except Exception as e:
                print(f"Failed to load world state: {e}")

    def to_dict(self):
        """Returns a serializable dictionary of the world state."""
        return {
            "tiles": self.tiles,
            "resources": self.resources,
            "production_rate": self.production_rate,
            "is_running": self.is_running
        }
