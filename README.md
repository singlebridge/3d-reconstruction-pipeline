<<<<<<< HEAD
# 3D Point Cloud Reconstruction Pipeline

This project implements a modular 3D reconstruction pipeline suitable for handling point cloud data (ShapeNet, KITTI, custom scans). It combines classic geometric processing (Open3D) with interfaces for state-of-the-art Deep Learning models (PMP-Net++, PU-GCN).

## Features

- **Preprocessing**: Statistical outlier removal and voxel downsampling.
- **Denoising**: Moving Least Squares (MLS) smoothing.
- **Deep Learning Support**: Interfaces for Point Cloud Completion and Upsampling.
- **Reconstruction**: Poisson Surface Reconstruction.
- **Visualization**: Step-by-step 3D visualization.

## Installation

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

Run the pipeline using `main.py`:

```bash
python main.py path/to/input.ply --output_file output.ply
```

### Optional Arguments

- `--nb_neighbors`: Neighbors for outlier removal (default: 20).
- `--std_ratio`: Std ratio for outlier removal (default: 2.0).
- `--voxel_size`: Voxel size for downsampling (optional).
- `--smooth_radius`: Radius for MLS smoothing (default: 0.1).
- `--reconstruction_depth`: Depth for Poisson reconstruction (default: 9).
- `--completion_model`: Path to PMP-Net++ model (optional).
- `--upsampling_model`: Path to PU-GCN model (optional).
- `--skip_vis`: Skip visualization windows.

## Deep Learning Models Integration

This pipeline includes placeholders for Deep Learning models. To enable them:

1. **Completion**: Clone [PMP-Net++](https://github.com/diviswen/PMP-Net) and adapt `pipeline/completion.py`.
2. **Upsampling**: Clone [PU-GCN](https://github.com/guochengqian/PU-GCN) and adapt `pipeline/upsampling.py`.

Update the `__init__` methods in the respective wrapper classes to load the weights.
=======
# 3d-reconstruction-pipeline
>>>>>>> 3ff7ce48d4d31329063b05917aedce86e342984c
