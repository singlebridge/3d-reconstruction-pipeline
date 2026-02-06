import open3d as o3d
import numpy as np
import os
import subprocess
import sys

def create_synthetic_data(filename="test_input.ply"):
    print("Generating synthetic data (sphere with noise)...")
    # Create a sphere
    mesh_sphere = o3d.geometry.TriangleMesh.create_sphere(radius=1.0)
    mesh_sphere.compute_vertex_normals()
    pcd = mesh_sphere.sample_points_poisson_disk(number_of_points=2000)
    
    # Add noise
    points = np.asarray(pcd.points)
    noise = np.random.normal(0, 0.02, size=points.shape)
    pcd.points = o3d.utility.Vector3dVector(points + noise)
    
    # Add outliers
    # We can rely on just noise for now, or add random points
    
    o3d.io.write_point_cloud(filename, pcd)
    print(f"Saved synthetic point cloud to {filename}")
    return filename

def run_pipeline(input_file, output_file="test_output.ply"):
    print("Running pipeline...")
    cmd = [
        sys.executable, "main.py", 
        input_file, 
        "--output_file", output_file,
        "--skip_vis"
    ]
    
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    print("STDOUT:", result.stdout)
    if result.stderr:
        print("STDERR:", result.stderr)
        
    if result.returncode != 0:
        print("Pipeline failed!")
        return False
    
    if os.path.exists(output_file):
        print(f"Success! Output generated at {output_file}")
        return True
    else:
        print("Pipeline finished but output file missing.")
        return False

if __name__ == "__main__":
    input_ply = "synthetic_test.ply"
    output_mesh = "synthetic_result.ply"
    
    create_synthetic_data(input_ply)
    success = run_pipeline(input_ply, output_mesh)
    
    if success:
        # Verify mesh has meaningful content
        mesh = o3d.io.read_triangle_mesh(output_mesh)
        print(f"Output Mesh: {len(mesh.vertices)} vertices, {len(mesh.triangles)} triangles")
        if len(mesh.vertices) > 0 and len(mesh.triangles) > 0:
            print("Verification PASSED.")
            # Clean up
            # os.remove(input_ply)
            # os.remove(output_mesh)
        else:
            print("Verification FAILED: Empty mesh.")
    else:
        print("Verification FAILED.")
