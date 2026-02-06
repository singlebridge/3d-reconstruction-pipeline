import open3d as o3d
import numpy as np

def segment_ransac(pcd, distance_threshold=0.01, min_points=50, max_planes=20):
    """
    Segment point cloud into planes using RANSAC.
    Point2CAD requires points to be labeled with a surface ID.
    
    Args:
        pcd (open3d.geometry.PointCloud): Input point cloud.
        distance_threshold (float): RANSAC distance threshold.
        min_points (int): Minimum points to consider a cluster valid.
        max_planes (int): Maximum number of planes to extract.
        
    Returns:
        pcd_labeled (open3d.geometry.PointCloud): Point cloud with 'surface_id' (handled conceptually, 
                                                  here we might just return the object or save logic later).
        labels (numpy.ndarray): Array of shape (N,) with integer surface IDs. 
                                -1 indicates noise/unsegmented.
        segments (list): List of pcd segments.
    """
    print(f"[Segmentation] Running Iterative RANSAC (max_planes={max_planes})...")
    
    # Work on a copy
    pcd_remaining = pcd
    labels = np.full(len(pcd.points), -1, dtype=int)
    
    # We need to track original indices to assign labels correctly
    # Since Open3D segment_plane returns indices of the current cloud subset,
    # we need a mapping strategy if we operate destructively.
    # Alternatively, we can just assign IDs to the extracted parts and re-assemble.
    
    segments = []
    
    # For now, let's keep it simple: extract planes, assign ID, keep remaining.
    # But matching back to original indices is tricky if we just use `select_by_index`.
    # A better way for simple labeling is to just color them or store separate sub-clouds.
    # Point2CAD expects an (N, 4) text/ply file: x, y, z, labeled_id.
    
    # Strategy: 
    # 1. Use an index array [0...N-1] tracking which original point is where.
    # 2. Extract inliers from current, assign label to those original indices.
    
    original_indices = np.arange(len(pcd.points))
    current_indices = original_indices.copy()
    
    surface_id = 0
    
    for i in range(max_planes):
        if len(current_indices) < min_points:
            break
            
        # Extract from the current remaining cloud
        # Note: Open3D select_by_index creates a new cloud, so we need to be careful with indexing.
        # It's better to build a temporary cloud from current_indices
        curr_pcd = pcd.select_by_index(current_indices)
        
        # RANSAC
        plane_model, inliers_local = curr_pcd.segment_plane(distance_threshold=distance_threshold,
                                                            ransac_n=3,
                                                            num_iterations=1000)
        
        if len(inliers_local) < min_points:
            break
            
        # inliers_local are indices into curr_pcd (which is mapped by current_indices)
        inliers_global = current_indices[inliers_local]
        
        # Assign label
        labels[inliers_global] = surface_id
        
        # Save segment for viz
        plane_pcd = curr_pcd.select_by_index(inliers_local)
        # plane_pcd.paint_uniform_color(np.random.rand(3))
        segments.append(plane_pcd)
        
        # Remove inliers from processing for next iteration
        # simple boolean mask
        mask = np.ones(len(current_indices), dtype=bool)
        mask[inliers_local] = False
        current_indices = current_indices[mask]
        
        surface_id += 1
        
    print(f"[Segmentation] Found {surface_id} planes. {len(current_indices)} points remaining unsegmented.")
    
    # Assign remaining points to a separate "noise" label or nearest plane? 
    # Point2CAD might expect typical surface IDs. let's leave -1 for noise for now or assign them to a catch-all.
    # But for robust input, maybe cluster the remaining non-planar parts using DBSCAN?
    
    if len(current_indices) > 0:
        # Optional: Euclidean clustering for non-planar objects
        print("[Segmentation] Clustering remaining points...")
        curr_pcd = pcd.select_by_index(current_indices)
        with o3d.utility.VerbosityContextManager(o3d.utility.VerbosityLevel.Debug) as cm:
             cluster_labels = np.array(curr_pcd.cluster_dbscan(eps=distance_threshold*2, min_points=10, print_progress=False))
        
        # cluster_labels has -1 for noise, 0..k for clusters
        # We need to offset them by current surface_id
        valid_cluster_mask = cluster_labels >= 0
        if np.any(valid_cluster_mask):
             cluster_labels[valid_cluster_mask] += surface_id
             max_found_cluster = cluster_labels.max()
             surface_id = max_found_cluster + 1
        
        # Map back
        labels[current_indices] = cluster_labels
        
    return pcd, labels
