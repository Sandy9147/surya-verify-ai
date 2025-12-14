"""
Quantification Module - SuryaVerify AI
Estimates PV panel area in square meters from detection results
Uses transparent pixel-to-area conversion based on image resolution
"""

import numpy as np
import cv2
from typing import Dict, Any, List


def quantify(inference_result: Dict[str, Any], row_data: Dict, buffer_radius_sqft: float) -> Dict[str, Any]:
    """
    Quantifies PV panel area from inference results
    
    Calculates:
    - Total PV panel area in square meters (m²)
    - Area of largest detected panel cluster
    - Pixel-to-area conversion based on buffer radius and image resolution
    
    Args:
        inference_result: Dictionary containing inference results from infer()
        row_data: Dictionary containing row data from Excel
        buffer_radius_sqft: Buffer radius used for image fetch (in square feet)
        
    Returns:
        Dictionary containing quantified metrics:
        {
            'pv_area_m2': float,
            'pv_area_sqft': float,
            'largest_panel_area_m2': float,
            'pixel_to_m2_ratio': float,
            'num_detections': int,
            'bounding_boxes': List,
            'buffer_radius_sqft': float
        }
    """
    print(f"  Quantifying PV panel area")
    
    has_solar = inference_result.get('has_solar', False)
    bboxes = inference_result.get('bounding_boxes', [])
    image_metadata = inference_result.get('image_metadata', {})
    
    if not has_solar or len(bboxes) == 0:
        return {
            'pv_area_m2': 0.0,
            'pv_area_sqft': 0.0,
            'largest_panel_area_m2': 0.0,
            'pixel_to_m2_ratio': 0.0,
            'num_detections': 0,
            'bounding_boxes': [],
            'buffer_radius_sqft': buffer_radius_sqft,
            'inference_result': inference_result
        }
    
    # Get image dimensions
    img_width = image_metadata.get('width', 1024)
    img_height = image_metadata.get('height', 1024)
    
    # Calculate pixel-to-area conversion
    # Buffer area in square meters
    buffer_area_sqm = buffer_radius_sqft * 0.092903  # Convert sqft to sqm
    
    # Image area in pixels
    img_area_pixels = img_width * img_height
    
    # Conversion factor: square meters per pixel
    pixel_to_m2_ratio = buffer_area_sqm / img_area_pixels
    
    # Calculate area for each bounding box
    panel_areas_m2 = []
    for bbox in bboxes:
        x1, y1, x2, y2 = bbox
        width_pixels = x2 - x1
        height_pixels = y2 - y1
        area_pixels = width_pixels * height_pixels
        area_m2 = area_pixels * pixel_to_m2_ratio
        panel_areas_m2.append(area_m2)
    
    # Total PV area
    total_pv_area_m2 = sum(panel_areas_m2)
    total_pv_area_sqft = total_pv_area_m2 / 0.092903
    
    # Largest panel area
    largest_panel_area_m2 = max(panel_areas_m2) if panel_areas_m2 else 0.0
    
    quantification_result = {
        'pv_area_m2': round(total_pv_area_m2, 2),
        'pv_area_sqft': round(total_pv_area_sqft, 2),
        'largest_panel_area_m2': round(largest_panel_area_m2, 2),
        'pixel_to_m2_ratio': pixel_to_m2_ratio,
        'num_detections': len(bboxes),
        'bounding_boxes': bboxes,
        'buffer_radius_sqft': buffer_radius_sqft,
        'inference_result': inference_result
    }
    
    print(f"  Total PV area: {total_pv_area_m2:.2f} m² ({total_pv_area_sqft:.2f} sq.ft)")
    
    return quantification_result

