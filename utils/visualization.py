import open3d as o3d

def visualize_steps(steps_dict):
    """
    Visualize a sequence of steps.
    
    Args:
        steps_dict (dict): Dictionary where keys are step names and values are geometries (PCD or Mesh).
    """
    print("[Visualization] Opening visualization windows...")
    
    for name, geometry in steps_dict.items():
        if geometry is None:
            continue
            
        print(f"Visualizing: {name}")
        
        # Add a coordinate frame for reference
        coord = o3d.geometry.TriangleMesh.create_coordinate_frame(size=0.1, origin=[0, 0, 0])
        
        o3d.visualization.draw_geometries([geometry, coord], 
                                          window_name=f"Pipeline Stage: {name}",
                                          width=800, height=600)
