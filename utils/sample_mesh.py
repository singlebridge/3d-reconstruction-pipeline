import open3d as o3d
import argparse
import os
import numpy as np

def sample_mesh_to_pcd(input_mesh_path, output_pcd_path, n_points=10000, add_noise=False):
    """
    Convert a mesh (OBJ/OFF/etc) to a Point Cloud by Poisson Disk Sampling.
    """
    if not os.path.exists(input_mesh_path):
        print(f"Error: File {input_mesh_path} not found.")
        return

    print(f"Loading mesh: {input_mesh_path}")
    mesh = o3d.io.read_triangle_mesh(input_mesh_path)
    
    if len(mesh.triangles) == 0:
        print("Error: Mesh has no triangles. It might already be a point cloud?")
        return

    print(f"Sampling {n_points} points...")
    pcd = mesh.sample_points_poisson_disk(number_of_points=n_points)
    
    if add_noise:
        print("Adding Gaussian noise (std=0.01)...")
        points = np.asarray(pcd.points)
        noise = np.random.normal(0, 0.01, size=points.shape)
        pcd.points = o3d.utility.Vector3dVector(points + noise)

    print(f"Saving to {output_pcd_path}")
    o3d.io.write_point_cloud(output_pcd_path, pcd)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Convert Mesh to Point Cloud (Sample)")
    parser.add_argument("input", help="Input mesh file (.obj, .off, .stl)")
    parser.add_argument("output", help="Output point cloud file (.ply, .pcd)")
    parser.add_argument("--points", type=int, default=10000, help="Number of points to sample")
    parser.add_argument("--noise", action="store_true", help="Add simulated sensor noise")
    
    args = parser.parse_args()
    
    sample_mesh_to_pcd(args.input, args.output, n_points=args.points, add_noise=args.noise)
