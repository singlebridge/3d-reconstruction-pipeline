import open3d as o3d
import numpy as np

def remove_outliers(pcd, nb_neighbors=20, std_ratio=2.0):
    """
    Remove statistical outliers from the point cloud.
    
    Args:
        pcd (open3d.geometry.PointCloud): Input point cloud.
        nb_neighbors (int): Number of neighbors to analyze for each point.
        std_ratio (float): Standard deviation ratio.
        
    Returns:
        open3d.geometry.PointCloud: Point cloud with outliers removed.
        list: Indices of the inliers.
    """
    print(f"[Preprocessing] Removing statistical outliers (nb_neighbors={nb_neighbors}, std_ratio={std_ratio})...")
    cl, ind = pcd.remove_statistical_outlier(nb_neighbors=nb_neighbors, std_ratio=std_ratio)
    # Alternatively, radius outlier removal can be used:
    # cl, ind = pcd.remove_radius_outlier(nb_points=16, radius=0.05)
    print(f"[Preprocessing] Retained {len(ind)} points out of {len(pcd.points)}.")
    return cl, ind

def downsample(pcd, voxel_size=0.05):
    """
    Downsample the point cloud using a voxel grid.
    
    Args:
        pcd (open3d.geometry.PointCloud): Input point cloud.
        voxel_size (float): Voxel size for downsampling.
        
    Returns:
        open3d.geometry.PointCloud: Downsampled point cloud.
    """
    print(f"[Preprocessing] Voxel downsampling (voxel_size={voxel_size})...")
    downpcd = pcd.voxel_down_sample(voxel_size=voxel_size)
    print(f"[Preprocessing] Downsampled from {len(pcd.points)} to {len(downpcd.points)} points.")
    return downpcd
