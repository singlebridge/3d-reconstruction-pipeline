import open3d as o3d
import numpy as np
import matplotlib.pyplot as plt

def poisson_reconstruction(pcd, depth=9, density_threshold=None):
    """
    Perform Poisson Surface Reconstruction.
    
    Args:
        pcd (open3d.geometry.PointCloud): Input point cloud with normals.
        depth (int): Depth of the octree. Higher values mean more detail but more noise.
        density_threshold (float, optional): Percentile to trim low density vertices (0.0 to 1.0).
        
    Returns:
        open3d.geometry.TriangleMesh: Reconstructed mesh.
    """
    print(f"[Reconstruction] Running Poisson Surface Reconstruction (depth={depth})...")
    # Poisson reconstruction
    with o3d.utility.VerbosityContextManager(o3d.utility.VerbosityLevel.Debug) as cm:
        mesh, densities = o3d.geometry.TriangleMesh.create_from_point_cloud_poisson(pcd, depth=depth)
    
    # Clean up mesh
    if density_threshold is not None:
        print(f"[Reconstruction] Trimming low density vertices (threshold percentile={density_threshold*100}%)...")
        densities = np.asarray(densities)
        
        # Optional: Visualize density
        # density_colors = plt.get_cmap('plasma')(
        #     (densities - densities.min()) / (densities.max() - densities.min()))
        # mesh.vertex_colors = o3d.utility.Vector3dVector(density_colors[:, :3])
        
        vertices_to_remove = densities < np.quantile(densities, density_threshold)
        mesh.remove_vertices_by_mask(vertices_to_remove)
    
    return mesh

def ball_pivoting(pcd, radii=None):
    """
    Perform Ball Pivoting Algorithm (BPA) reconstruction.
    
    Args:
        pcd (open3d.geometry.PointCloud): Input point cloud with normals.
        radii (list, optional): List of radii to try.
        
    Returns:
        open3d.geometry.TriangleMesh: Reconstructed mesh.
    """
    if radii is None:
        # Auto-estimate radius based on average distance
        dists = pcd.compute_nearest_neighbor_distance()
        avg_dist = np.mean(dists)
        radii = [avg_dist, avg_dist * 2, avg_dist * 4]
        
    print(f"[Reconstruction] Running Ball Pivoting Algorithm (radii={radii})...")
    mesh = o3d.geometry.TriangleMesh.create_from_point_cloud_ball_pivoting(
        pcd, o3d.utility.DoubleVector(radii))
    
    return mesh
