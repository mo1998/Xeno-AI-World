# Xeno AI - Real-Time Grid UI

A high-performance, web-based 36x18 grid simulation where five autonomous elements move randomly in real-time.

## Features
- **Real-Time Updates**: Powered by FastAPI and Socket.IO for low-latency communication.
- **Dynamic Grid**: A 36x18 responsive grid rendered on an HTML5 Canvas (1200x600 pixels).
- **Autonomous Agents**: 5 elements with unique colors moving randomly every second.
- **Headless Compatible**: Designed to run on remote servers and viewed via any modern web browser.

## Tech Stack
- **Backend**: Python 3.11, FastAPI, python-socketio, Uvicorn
- **Frontend**: HTML5 Canvas, Socket.io Client, CSS3

## Getting Started

### 1. Environment Setup
It is recommended to use the provided Conda environment:
```bash
conda activate xeno
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Run the Application
Start the FastAPI server:
```bash
python app.py
```

### 4. Access the UI
Open your browser and navigate to:
`http://localhost:8000`

(If running on a remote server, replace `localhost` with the server's IP address.)

## Project Structure
- `app.py`: The FastAPI backend containing the simulation logic and Socket.IO server.
- `static/index.html`: The frontend visualization using HTML5 Canvas.
- `requirements.txt`: List of necessary Python packages.
