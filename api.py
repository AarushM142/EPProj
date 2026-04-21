from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from math_engine import QuantumEngine
import numpy as np

app = FastAPI()

# Enable CORS for React frontend (Vite defaults to port 5173)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For production, restrict this to the frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

engine = QuantumEngine()

@app.get("/orbital")
async def get_orbital(
    n: int = Query(2, ge=1, le=5),
    l: int = Query(0, ge=0),
    m: int = Query(0)
):
    """
    Returns a point cloud for the specified quantum numbers.
    """
    # Simple validation log
    print(f"Calculating orbital for n={n}, l={l}, m={m}")
    
    # Generate point cloud data
    x, y, z, intensities, total_sampled = engine.generate_point_cloud(n, l, m)
    
    # Pre-calculate colors for the frontend to reduce client-side processing
    # Map intensity to a point cloud intensity value [0, 1]
    if len(intensities) > 0:
        max_i = np.max(intensities)
        min_i = np.min(intensities)
        range_i = max_i - min_i if max_i != min_i else 1.0
        normalized_intensities = (intensities - min_i) / range_i
    else:
        normalized_intensities = intensities

    # Return as primitive lists for JSON serialization
    return {
        "x": x.tolist(),
        "y": y.tolist(),
        "z": z.tolist(),
        "intensities": normalized_intensities.tolist(),
        "count": len(x),
        "total_sampled": total_sampled
    }

@app.get("/analytics")
async def get_analytics(
    n: int = Query(2, ge=1, le=5),
    l: int = Query(0, ge=0)
):
    """
    Returns radial distribution data for charting.
    """
    r_vals, R_vals, prob_density = engine.get_radial_data(n, l)
    
    # Peak probability point
    peak_idx = np.argmax(prob_density)
    peak_r = float(r_vals[peak_idx])
    
    chart_data = []
    for i in range(len(r_vals)):
        chart_data.append({
            "r": float(round(r_vals[i], 2)),
            "probability": float(round(prob_density[i], 4)),
            "amplitude": float(round(R_vals[i], 4))
        })
        
    return {
        "chartData": chart_data,
        "peakR": peak_r,
        "nodes": n - l - 1
    }

@app.get("/health")
async def health():
    return {"status": "ok"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
