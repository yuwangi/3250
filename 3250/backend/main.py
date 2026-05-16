from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from .models import CalculationRequest, CalculationResponse, Plane, Point3D
from .geometry import fit_plane, process_point_set
import logging
import uvicorn

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger("geometry-api")

app = FastAPI(title="Geometry Fitting API", description="High-precision plane and segment fitting API")

# Setup CORS for cross-origin access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, restrict this to specific trusted domains
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/calculate", response_model=CalculationResponse)
async def calculate_geometry(request: CalculationRequest):
    """
    Process 4 sets of 3D points:
    1. Fit a global plane.
    2. For each set: reorder, project, and fit segments.
    3. Calculate precision.
    """
    try:
        logger.info(f"Received calculation request for 4 point sets")
        
        # Combine all points to fit the global plane
        all_points = []
        for ps in request.point_sets:
            all_points.extend(ps)
            
        if not all_points:
            raise HTTPException(status_code=400, detail="Point sets cannot be empty")
            
        # 1. Fit best plane
        plane = fit_plane(all_points)
        logger.info(f"Fitted plane with normal: {plane.normal}")
        
        # 2. Process each set
        results = []
        for i, ps in enumerate(request.point_sets):
            logger.info(f"Processing point set {i+1} with {len(ps)} points")
            result = process_point_set(ps, plane)
            results.append(result)
            
        # 3. Calculate total precision (average RMSE)
        total_precision = sum(r.precision for r in results) / len(results)
        
        return CalculationResponse(
            plane=plane,
            results=results,
            total_precision=total_precision
        )
        
    except Exception as e:
        logger.error(f"Error during calculation: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
