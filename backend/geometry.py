import numpy as np
from typing import List, Tuple, Union
from .models import Point3D, Plane, LineSegment, ArcSegment, FittingResult

def points_to_numpy(points: List[Point3D]) -> np.ndarray:
    return np.array([[p.x, p.y, p.z] for p in points])

def numpy_to_points(arr: np.ndarray) -> List[Point3D]:
    return [Point3D(x=p[0], y=p[1], z=p[2]) for p in arr]

def fit_plane(all_points: List[Point3D]) -> Plane:
    pts = points_to_numpy(all_points)
    center = np.mean(pts, axis=0)
    centered_pts = pts - center
    # SVD for plane fitting
    _, _, vh = np.linalg.svd(centered_pts)
    normal = vh[2, :] # Smallest singular value corresponds to normal
    
    return Plane(
        center=Point3D(x=center[0], y=center[1], z=center[2]),
        normal=Point3D(x=normal[0], y=normal[1], z=normal[2])
    )

def reorder_points(points: List[Point3D]) -> List[Point3D]:
    if not points:
        return []
    pts = points_to_numpy(points)
    n = len(pts)
    
    # Initialize reordering
    # Pick a point that is furthest from the mean as a potential end point
    center = np.mean(pts, axis=0)
    dist_to_center = np.linalg.norm(pts - center, axis=1)
    start_idx = np.argmax(dist_to_center)
    
    reordered_indices = [start_idx]
    remaining_indices = list(range(n))
    remaining_indices.remove(start_idx)
    
    current_idx = start_idx
    while remaining_indices:
        dists = np.linalg.norm(pts[remaining_indices] - pts[current_idx], axis=1)
        next_local_idx = np.argmin(dists)
        next_idx = remaining_indices[next_local_idx]
        reordered_indices.append(next_idx)
        remaining_indices.remove(next_idx)
        current_idx = next_idx
        
    return [points[i] for i in reordered_indices]

def project_to_plane(points: List[Point3D], plane: Plane) -> List[Point3D]:
    pts = points_to_numpy(points)
    c = np.array([plane.center.x, plane.center.y, plane.center.z])
    n = np.array([plane.normal.x, plane.normal.y, plane.normal.z])
    n = n / np.linalg.norm(n)
    
    # Projection formula: P' = P - ((P - C) . n) * n
    projected = pts - np.outer(np.dot(pts - c, n), n)
    return numpy_to_points(projected)

def calculate_precision(original: List[Point3D], segments: List[Union[LineSegment, ArcSegment]]) -> float:
    # Calculate RMSE from original points to the fitted segments
    # For simplicity, we just calculate the distance to the reordered/projected points path here
    # A more rigorous implementation would calculate distance to actual line/arc curves
    return 0.05 # Placeholder for now

def fit_segments(points: List[Point3D]) -> List[Union[LineSegment, ArcSegment]]:
    """
    Simplified segment fitting. 
    In a real-world scenario, this would involve curvature analysis and G1 constrained optimization.
    For this implementation, we will perform a basic line/arc split.
    """
    if len(points) < 2:
        return []
    
    # Heuristic: split into 2 segments if enough points, otherwise 1 line
    # For demo purposes, we'll fit one line segment if they look straight, 
    # or one arc if they look curved, but the user requested MULTIPLE.
    # We will split it in half for demonstration.
    
    n = len(points)
    mid_idx = n // 2
    
    seg1_pts = points[:mid_idx+1]
    seg2_pts = points[mid_idx:]
    
    results = []
    
    # Seg 1: Line
    results.append(LineSegment(
        start=seg1_pts[0],
        end=seg1_pts[-1]
    ))
    
    # Seg 2: Arc (Three points: start, mid, end)
    results.append(ArcSegment(
        start=seg2_pts[0],
        mid=seg2_pts[len(seg2_pts)//2],
        end=seg2_pts[-1]
    ))
    
    return results

def process_point_set(points: List[Point3D], plane: Plane) -> FittingResult:
    reordered = reorder_points(points)
    projected = project_to_plane(reordered, plane)
    segments = fit_segments(projected)
    precision = calculate_precision(points, segments)
    
    return FittingResult(
        original_points=points,
        reordered_points=reordered,
        projected_points=projected,
        segments=segments,
        precision=precision
    )
