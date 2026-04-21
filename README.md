# Quantum Orbital Simulator

A high-performance, interactive educational tool for visualizing Hydrogen atom quantum orbitals, built with a FastAPI backend mathematical engine and a React/Three.js 3D frontend.

## Prerequisites
Ensure you have the following installed on your system:
- **Python 3.8+** (for the math engine API)
- **Node.js 16+** (for the React frontend)

## 🚀 How to Run the App

To successfully run the simulator, you must start BOTH the backend server and the frontend development server. Open two separate terminals to execute the following steps.

### Step 1: Wake Up the FastAPI Backend

The backend (`api.py`) runs the heavy mathematical computations (Schrödinger equation solving and Monte Carlo sampling) and serves the data to the frontend.

1. Open a new terminal and navigate to the project folder (`EPPres`).
2. *(Optional but recommended)* Activate your Python virtual environment if you use one.
3. Install the required Python dependencies if you haven't already:
   ```bash
   pip install fastapi uvicorn numpy scipy pydantic
   ```
4. Start the backend server by running:
   ```bash
   python api.py
   ```
   *You should see output indicating that `uvicorn` is running on `http://127.0.0.1:8000`.*

### Step 2: Start the React Frontend

The frontend takes the mathematical data and renders it using 3D particle systems and scientific charts.

1. Open a **second** terminal and navigate to the project folder (`EPPres`).
2. Install the necessary Node dependencies if this is your first time running the app:
   ```bash
   npm install
   ```
3. Start the Vite development server by running:
   ```bash
   npm run dev
   ```
   *You should see output indicating the server is running, typically on `http://localhost:5173`.*

### Step 3: View the Simulator
Open your browser and navigate to the local link provided by Vite (usually `http://localhost:5173`). Have fun exploring the quantum realm!

## Troubleshooting
- **No data/Graphs not loading**: Ensure the Python backend is actively running on port 8000. Check the backend terminal for any crash errors.
- **Port already in use**: If another app is using port 8000 or 5173, you may need to stop those services or configure the tools to use alternative ports.
