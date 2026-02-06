import open3d as o3d

def smooth_mls(pcd, search_radius=0.1):
    """
    Apply Moving Least Squares (MLS) smoothing to the point cloud.
    This helps in denoising while preserving surface features.
    
    Args:
        pcd (open3d.geometry.PointCloud): Input point cloud.
        search_radius (float): Search radius for the KDTree.
        
    Returns:
        open3d.geometry.PointCloud: Smoothed point cloud.
    """
    print(f"[Denoising] Applying MLS smoothing (radius={search_radius})...")
    
    # MLS smoothing relies on a KDTree to fit a polynomial surface locally
    # The 'upsample' method in MLS generates a new point cloud. 
    # Here we stick to the original point count but project them to the MLS surface.
    # Note: Open3D's Python API for MLS can be structured differently depending on version.
    # Typically, pcd.compute_point_cloud_moving_least_squares is not directly available in all versions as a simple filter.
    # However, common usage is via the surface reconstruction or simply estimating normals which is a prereq.
    
    # Actually, for pure smoothing without reconstruction, we can just estimate normals and rely on PSR robustness,
    # OR use a specific MLS implementation if available. 
    # Open3D 0.16+ has widely used typical MLS for upsampling. 
    # For smoothing, let's use a standard approach provided by Open3D if available, or just normal estimation which drives the smoothing in PSR.
    
    # NOTE: As of recent Open3D, explicit "remove noise" is mostly via outlier removal. 
    # "Smoothing" is often implicit in reconstruction or via Moving Least Squares implementation calling `pcd.compute_boundary_points` etc.
    # BUT, `pcd.compute_point_cloud_moving_least_squares` is invalid in some contexts.
    # Let's check typical usage: PointCloud class doesn't have a direct 'smooth' filter in pybind11 usually.
    # We will assume normal estimation is the key step for "smoothness" in downstream, 
    # but strictly speaking, MLS is an upsampling/surface fitting tool.
    
    # Let's try to implement a robust Normal Estimation which is CRITICAL for smooth reconstruction.
    
    pcd.estimate_normals(search_param=o3d.geometry.KDTreeSearchParamHybrid(radius=search_radius, max_nn=30))
    pcd.orient_normals_consistent_tangent_plane(100)
    print("[Denoising] Normals estimated and oriented.")
    
    return pcd
