import open3d as o3d
import argparse
import os
import sys

# Add project root to path if needed, though usually not if running from root
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from pipeline import preprocessing, denoising, reconstruction, completion, upsampling, segmentation, parametric
from utils import visualization

def main():
    parser = argparse.ArgumentParser(description="3D Point Cloud Reconstruction Pipeline")
    parser.add_argument("input_file", help="Path to input point cloud file (ply, pcd, xyz)")
    parser.add_argument("--output_file", help="Path to save output mesh", default="output_mesh.ply")
    parser.add_argument("--nb_neighbors", type=int, default=20, help="Outlier removal neighbors")
    parser.add_argument("--std_ratio", type=float, default=2.0, help="Outlier removal std ratio")
    parser.add_argument("--voxel_size", type=float, default=None, help="Downsampling voxel size")
    parser.add_argument("--smooth_radius", type=float, default=0.1, help="MLS smoothing radius")
    parser.add_argument("--reconstruction_depth", type=int, default=9, help="Poisson reconstruction depth")
    parser.add_argument("--completion_model", help="Path to completion model checkpoint", default=None)
    parser.add_argument("--upsampling_model", help="Path to upsampling model checkpoint", default=None)
    parser.add_argument("--parametric", action="store_true", help="Enable Point2CAD parametric reconstruction")
    parser.add_argument("--skip_vis", action="store_true", help="Skip visualization")

    args = parser.parse_args()

    if not os.path.exists(args.input_file):
        print(f"Error: Input file {args.input_file} not found.")
        return

    # Load Point Cloud
    print(f"Loading {args.input_file}...")
    pcd = o3d.io.read_point_cloud(args.input_file)
    print(pcd)
    
    vis_steps = {"Input": pcd}

    # 1. Preprocessing
    cl, ind = preprocessing.remove_outliers(pcd, nb_neighbors=args.nb_neighbors, std_ratio=args.std_ratio)
    vis_steps["Outlier Removal"] = cl
    
    if args.voxel_size:
        cl = preprocessing.downsample(cl, voxel_size=args.voxel_size)
        vis_steps["Downsampled"] = cl

    # 2. Denoising / Smoothing
    smoothed = denoising.smooth_mls(cl, search_radius=args.smooth_radius)
    vis_steps["Smoothed"] = smoothed

    # 3. Completion (Optional Deep Learning)
    completer = completion.PointCloudCompletion(model_path=args.completion_model)
    completed = completer.complete(smoothed)
    if completed is not smoothed:
        vis_steps["Completed"] = completed

    # 4. Upsampling (Optional Deep Learning)
    upsampler = upsampling.PointCloudUpsampling(model_path=args.upsampling_model)
    upsampled = upsampler.upsample(completed)
    if upsampled is not completed:
        vis_steps["Upsampled"] = upsampled

    # Ensure normals are computed/oriented for reconstruction
    if not upsampled.has_normals():
        print("Estimating normals for reconstruction...")
        upsampled.estimate_normals()
        upsampled.orient_normals_consistent_tangent_plane(100)

    # 5a. Parametric Reconstruction (Point2CAD)
    if args.parametric:
        print("\n--- Starting Parametric Reconstruction (Point2CAD) ---")
        # 1. Segment
        seg_pcd, labels = segmentation.segment_ransac(upsampled)
        vis_steps["Segmented"] = seg_pcd # Note: Visualization might need custom color handling for labels
        
        # 2. Reconstruct
        p2c = parametric.Point2CADWrapper()
        p2c_out = p2c.reconstruct(seg_pcd, labels)
        
        if p2c_out:
            print(f"Parametric reconstruction results saved to {p2c_out}")
            # Try to load result for viz if possible (e.g. obj file)
            # This depends on what point2cad outputs exactly.
            pass
            
    # 5b. Surface Reconstruction (Poisson)
    mesh = reconstruction.poisson_reconstruction(upsampled, depth=args.reconstruction_depth)
    vis_steps["Reconstructed Mesh (Poisson)"] = mesh

    # Save Output
    print(f"Saving output to {args.output_file}...")
    o3d.io.write_triangle_mesh(args.output_file, mesh)

    # Visualization
    if not args.skip_vis:
        visualization.visualize_steps(vis_steps)

if __name__ == "__main__":
    main()
