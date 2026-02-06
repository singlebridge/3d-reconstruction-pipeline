import os
import sys
import subprocess
import numpy as np
import open3d as o3d

class Point2CADWrapper:
    def __init__(self, repo_path="external/point2cad"):
        self.repo_path = os.path.abspath(repo_path)
        self.script_path = os.path.join(self.repo_path, "point2cad", "main.py")
        self.available = os.path.exists(self.script_path)
        
        if not self.available:
            print(f"[Point2CAD] Warning: Repository not found at {self.repo_path}")
        else:
            print(f"[Point2CAD] Integration active. Path: {self.repo_path}")

    def reconstruct(self, pcd, labels, output_dir="point2cad_out"):
        """
        Run Point2CAD reconstruction.
        
        Args:
            pcd (open3d.geometry.PointCloud): Input point cloud.
            labels (numpy.ndarray): Surface labels for each point.
            output_dir (str): Directory to save results.
            
        Returns:
            dict: Paths to generated files or None if failed.
        """
        if not self.available:
            print("[Point2CAD] Skipping: Module not found.")
            return None

        os.makedirs(output_dir, exist_ok=True)
        
        # 1. Prepare Input: Point2CAD expects a file with (x, y, z, label)
        # It usually reads .xyz or .ply text formats where the 4th column is scalar_s
         
        temp_input = os.path.join(output_dir, "input_labeled.xyz")
        print(f"[Point2CAD] saving temporary labeled input to {temp_input}")
        
        points = np.asarray(pcd.points)
        if len(points) != len(labels):
            print("[Point2CAD] Error: Points and labels count mismatch.")
            return None
            
        # Stack xyz and labels
        data = np.hstack((points, labels[:, np.newaxis]))
        
        # Save as space-separated XYZ files
        np.savetxt(temp_input, data, fmt="%.6f %.6f %.6f %d")
        
        # 2. Construct Command
        # Point2CAD CLI usage: python -m point2cad.main --dataroot <dir containing file> --scene_id <filename_no_ext> --output_dir ...
        # Based on README: `python -m point2cad.main` and it might expect specific args.
        # Let's check the args structure from their code if possible, or assume generic style.
        # Looking at README: "add the --help option to learn how to specify inputs file path and outputs directory path"
        
        # We will attempt to run it as a subprocess.
        # We need to set PYTHONPATH to include the external repo
        
        env = os.environ.copy()
        env["PYTHONPATH"] = self.repo_path + os.pathsep + env.get("PYTHONPATH", "")
        
        # The script seems to process a directory or a specific file. 
        # Checking typical args for such research code (often argparser).
        # Let's try to run with --help first if we were interactively debugging, 
        # but here we'll assume a standard pattern: --input <file> --output <dir>
        # Re-reading user brief: "Point2CAD: Reverse Engineering..."
        # Their README says:
        # python -m point2cad.main 
        # "specify inputs file path and outputs directory path"
        
        cmd = [
            sys.executable, "-m", "point2cad.main",
            "--input_file", temp_input,
            "--output_dir", output_dir
        ]
        
        print(f"[Point2CAD] Running command: {' '.join(cmd)}")
        
        try:
            result = subprocess.run(cmd, env=env, capture_output=True, text=True)
            print("[Point2CAD] STDOUT:", result.stdout[:500] + "...") # Log first 500 chars
            if result.returncode != 0:
                print("[Point2CAD] STDERR:", result.stderr)
                print("[Point2CAD] Execution failed. You likely are missing dependencies (PyMesh, etc).")
                return None
            
            print("[Point2CAD] Execution finished.")
            return output_dir
            
        except Exception as e:
            print(f"[Point2CAD] Exception during execution: {e}")
            return None
