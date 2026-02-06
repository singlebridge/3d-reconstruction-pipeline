import pandas as pd
import argparse
import os
import sys

def extract_abc_parquet(parquet_file, output_dir, limit=5, list_only=False):
    """
    Extract OBJ files from ABC Dataset Parquet/HuggingFace format.
    """
    if not os.path.exists(parquet_file):
        print(f"Error: File {parquet_file} not found.")
        return

    print(f"Loading parquet file: {parquet_file}...")
    try:
        df = pd.read_parquet(parquet_file, engine='fastparquet')
    except Exception as e:
        print(f"Error reading parquet file: {e}")
        print("Make sure you have pyarrow or fastparquet installed.")
        return

    print(f"Loaded {len(df)} rows.")
    print(f"Columns: {df.columns.tolist()}")
    
    if list_only:
        return

    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        print(f"Created output directory: {output_dir}")

    count = 0
    # Try to identify object column
    # Common HuggingFace 3D dataset keys: 'obj', 'glTF', 'mesh', 'file'
    valid_keys = ['obj', 'mesh', 'bytes', 'content', 'file']
    data_key = None
    
    for key in valid_keys:
        if key in df.columns:
            data_key = key
            break
            
    if not data_key:
        print(f"Warning: Could not automatically identify 3D data column from {df.columns.tolist()}.")
        print("Attempting to inspect first row...")
        if len(df) > 0:
            print(df.iloc[0])
        return

    print(f"Extracting data from column: '{data_key}' (Limit: {limit})...")

    for idx, row in df.iterrows():
        if count >= limit:
            break
            
        # Try to find a filename
        file_id = f"object_{idx}"
        if 'file_id' in row:
             file_id = str(row['file_id'])
        elif 'id' in row:
             file_id = str(row['id'])
        elif 'name' in row:
             file_id = str(row['name'])
             
        # Content
        content = row[data_key]
        
        # Determine extension and mode
        ext = ".obj" # Default assumption for ABC
        mode = 'w'
        
        if isinstance(content, bytes):
            mode = 'wb'
            # Naive header check
            if content.startswith(b'ply'):
                ext = ".ply"
            elif content.startswith(b'#') or b'v ' in content[:100]:
                ext = ".obj"
        elif isinstance(content, str):
            mode = 'w'
            if 'ply' in content[:20]:
                ext = ".ply"
            
        filename = f"{file_id}{ext}"
        out_path = os.path.join(output_dir, filename)
        
        try:
            with open(out_path, mode) as f:
                f.write(content)
            print(f"[{count+1}/{limit}] Saved {out_path}")
            count += 1
        except Exception as e:
            print(f"Failed to write {filename}: {e}")

    print("Extraction complete.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Extract ABC Dataset Parquet File")
    parser.add_argument("input_file", help="Path to .parquet file")
    parser.add_argument("--output_dir", default="extracted_abc", help="Directory to save extracted files")
    parser.add_argument("--limit", type=int, default=5, help="Number of files to extract")
    parser.add_argument("--list", action="store_true", help="List columns only")
    
    args = parser.parse_args()
    
    extract_abc_parquet(args.input_file, args.output_dir, args.limit, args.list)
