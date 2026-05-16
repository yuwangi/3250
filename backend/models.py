from pydantic import BaseModel, Field
from typing import List, Optional, Union

class Point3D(BaseModel):
    x: float
    y: float
    z: float

class Point2D(BaseModel):
    x: float
    y: float

class Plane(BaseModel):
    center: Point3D
    normal: Point3D

class LineSegment(BaseModel):
    type: str = "line"
    start: Point3D
    end: Point3D

class ArcSegment(BaseModel):
    type: str = "arc"
    start: Point3D
    mid: Point3D
    end: Point3D

class FittingResult(BaseModel):
    original_points: List[Point3D]
    reordered_points: List[Point3D]
    projected_points: List[Point3D]
    segments: List[Union[LineSegment, ArcSegment]]
    precision: float # RMSE

class CalculationRequest(BaseModel):
    point_sets: List[List[Point3D]] = Field(..., max_items=4, min_items=4)

class CalculationResponse(BaseModel):
    plane: Plane
    results: List[FittingResult]
    total_precision: float
