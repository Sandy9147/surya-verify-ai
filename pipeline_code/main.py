"""
Main Pipeline Entry Point - SuryaVerify AI
Reads Excel file with sample_id, latitude, longitude and orchestrates verification workflow
Generates JSON output and visual artifacts for each verification
"""

import pandas as pd
import json
import os
import sys
from pathlib import Path
from datetime import datetime

# Import pipeline modules
from fetch_image import fetch_image
from infer import infer
from quantify import quantify
from qc_check import qc_check
from utils import create_visual_artifact


def main(excel_file_path: str, output_dir: str = None):
    """
    Main pipeline function that reads Excel file and processes each row
    
    Args:
        excel_file_path: Path to the Excel file (.xlsx)
        output_dir: Output directory for results (default: prediction_files/output)
    """
    # Validate file exists
    if not os.path.exists(excel_file_path):
        print(f"Error: File not found: {excel_file_path}")
        sys.exit(1)
    
    # Set up output directory
    if output_dir is None:
        project_root = Path(__file__).parent.parent
        output_dir = project_root / "prediction_files" / "output"
    else:
        output_dir = Path(output_dir)
    
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Read Excel file
    print(f"Reading Excel file: {excel_file_path}")
    try:
        df = pd.read_excel(excel_file_path)
        print(f"Loaded {len(df)} rows from Excel file")
    except Exception as e:
        print(f"Error reading Excel file: {e}")
        sys.exit(1)
    
    # Validate required columns
    required_cols = ['sample_id', 'latitude', 'longitude']
    missing_cols = [col for col in required_cols if col not in df.columns]
    if missing_cols:
        print(f"Error: Missing required columns: {missing_cols}")
        print(f"Found columns: {list(df.columns)}")
        sys.exit(1)
    
    # Store all results
    all_results = []
    
    # Loop through each row
    for index, row in df.iterrows():
        sample_id = row.get('sample_id', f"sample_{index + 1}")
        print(f"\n--- Processing {sample_id} ({index + 1}/{len(df)}) ---")
        
        # Convert row to dictionary for easier access
        row_data = row.to_dict()
        
        try:
            # Step 1: Fetch image with buffer search
            print("Step 1: Fetching image...")
            image_path, buffer_radius_sqft = fetch_image(row_data)
            
            # Step 2: Run solar detection inference
            print("Step 2: Running solar detection...")
            inference_result = infer(image_path, row_data)
            
            # Step 3: Quantify PV area
            print("Step 3: Quantifying PV area...")
            quantification_result = quantify(inference_result, row_data, buffer_radius_sqft)
            
            # Step 4: QC check
            print("Step 4: Performing QC check...")
            qc_result = qc_check(quantification_result, row_data)
            
            # Step 5: Generate output JSON
            result_json = _generate_result_json(sample_id, row_data, image_path, 
                                               inference_result, quantification_result, qc_result)
            
            # Save JSON output
            json_filename = f"{sample_id}_result.json"
            json_path = output_dir / json_filename
            with open(json_path, 'w') as f:
                json.dump(result_json, f, indent=2)
            print(f"  JSON saved: {json_path}")
            
            # Step 6: Create visual artifact
            print("Step 6: Creating visual artifact...")
            artifact_path = create_visual_artifact(
                image_path, inference_result, quantification_result, qc_result, 
                sample_id, output_dir
            )
            print(f"  Visual artifact saved: {artifact_path}")
            
            all_results.append(result_json)
            print(f"[OK] {sample_id} processing completed successfully")
            
        except Exception as e:
            print(f"[ERROR] Error processing {sample_id}: {e}")
            import traceback
            traceback.print_exc()
            
            # Create error result
            error_result = {
                'sample_id': sample_id,
                'timestamp': datetime.now().isoformat(),
                'status': 'ERROR',
                'error': str(e),
                'latitude': row_data.get('latitude'),
                'longitude': row_data.get('longitude')
            }
            all_results.append(error_result)
            continue
    
    # Save summary JSON
    summary_path = output_dir / "summary_results.json"
    with open(summary_path, 'w') as f:
        json.dump(all_results, f, indent=2)
    print(f"\n[OK] Summary saved: {summary_path}")
    
    # Print summary statistics
    _print_summary(all_results)
    
    print("\n--- Pipeline completed ---")


def _generate_result_json(sample_id: str, row_data: dict, image_path: str,
                          inference_result: dict, quantification_result: dict, 
                          qc_result: dict) -> dict:
    """
    Generates JSON output record for a single verification
    """
    return {
        'sample_id': sample_id,
        'timestamp': datetime.now().isoformat(),
        'status': 'SUCCESS',
        'coordinates': {
            'latitude': float(row_data.get('latitude', 0)),
            'longitude': float(row_data.get('longitude', 0))
        },
        'solar_detection': {
            'has_solar': inference_result.get('has_solar', False),
            'confidence_score': round(inference_result.get('confidence_score', 0.0), 3)
        },
        'pv_area': {
            'area_m2': quantification_result.get('pv_area_m2', 0.0),
            'area_sqft': quantification_result.get('pv_area_sqft', 0.0),
            'largest_panel_area_m2': quantification_result.get('largest_panel_area_m2', 0.0),
            'num_detections': quantification_result.get('num_detections', 0)
        },
        'buffer_radius_sqft': quantification_result.get('buffer_radius_sqft', 0.0),
        'qc_status': qc_result.get('qc_status', 'NOT_VERIFIABLE'),
        'qc_score': qc_result.get('qc_score', 0.0),
        'qc_flags': qc_result.get('qc_flags', []),
        'warnings': qc_result.get('warnings', []),
        'image_metadata': {
            'image_path': image_path,
            'width': inference_result.get('image_metadata', {}).get('width', 0),
            'height': inference_result.get('image_metadata', {}).get('height', 0)
        },
        'bounding_boxes': quantification_result.get('bounding_boxes', [])
    }


def _print_summary(all_results: list):
    """
    Prints summary statistics
    """
    total = len(all_results)
    successful = sum(1 for r in all_results if r.get('status') == 'SUCCESS')
    errors = total - successful
    
    if successful > 0:
        has_solar = sum(1 for r in all_results if r.get('solar_detection', {}).get('has_solar', False))
        verifiable = sum(1 for r in all_results if r.get('qc_status') == 'VERIFIABLE')
        
        print(f"\n--- Summary Statistics ---")
        print(f"Total samples: {total}")
        print(f"Successful: {successful}")
        print(f"Errors: {errors}")
        print(f"Solar detected: {has_solar}")
        print(f"Verifiable: {verifiable}")
        print(f"Not verifiable: {successful - verifiable}")


if __name__ == "__main__":
    # Default Excel file path (can be overridden via command line)
    if len(sys.argv) > 1:
        excel_file = sys.argv[1]
    else:
        # Default: look for Excel file in project root or prediction_files directory
        project_root = Path(__file__).parent.parent
        excel_file = project_root / "prediction_files" / "input.xlsx"
        
        # If not found, prompt user
        if not excel_file.exists():
            excel_file = input("Enter path to Excel file: ").strip()
    
    main(excel_file)

