"""
Utility Functions - SuryaVerify AI
Helper functions for visual artifacts and other utilities
"""

import cv2
import numpy as np
from pathlib import Path
from typing import Dict, Any, List


def create_visual_artifact(image_path: str, inference_result: Dict[str, Any],
                           quantification_result: Dict[str, Any], qc_result: Dict[str, Any],
                           sample_id: str, output_dir: Path) -> str:
    """
    Creates visual artifact (PNG/JPEG overlay) showing detection results
    
    Args:
        image_path: Path to the original image
        inference_result: Inference results with bounding boxes
        quantification_result: Quantification results
        qc_result: QC check results
        sample_id: Sample identifier
        output_dir: Output directory for artifacts
        
    Returns:
        Path to the saved visual artifact
    """
    # Load image
    image = cv2.imread(image_path)
    if image is None:
        raise ValueError(f"Could not load image: {image_path}")
    
    # Create overlay
    overlay = image.copy()
    
    # Draw bounding boxes
    bboxes = quantification_result.get('bounding_boxes', [])
    has_solar = inference_result.get('has_solar', False)
    confidence = inference_result.get('confidence_score', 0.0)
    qc_status = qc_result.get('qc_status', 'NOT_VERIFIABLE')
    
    # Color coding
    if has_solar:
        color = (0, 255, 0)  # Green for solar detected
    else:
        color = (0, 0, 255)  # Red for no solar
    
    # Draw bounding boxes
    for bbox in bboxes:
        x1, y1, x2, y2 = [int(coord) for coord in bbox]
        cv2.rectangle(overlay, (x1, y1), (x2, y2), color, 2)
    
    # Add text annotations
    font = cv2.FONT_HERSHEY_SIMPLEX
    font_scale = 0.6
    thickness = 2
    
    # Top-left corner: Sample ID and status
    y_offset = 30
    cv2.putText(overlay, f"Sample: {sample_id}", (10, y_offset), 
                font, font_scale, (255, 255, 255), thickness)
    y_offset += 25
    cv2.putText(overlay, f"Solar: {'YES' if has_solar else 'NO'}", (10, y_offset),
                font, font_scale, color, thickness)
    y_offset += 25
    cv2.putText(overlay, f"Confidence: {confidence:.3f}", (10, y_offset),
                font, font_scale, (255, 255, 255), thickness)
    y_offset += 25
    
    if has_solar:
        pv_area = quantification_result.get('pv_area_m2', 0.0)
        cv2.putText(overlay, f"PV Area: {pv_area:.2f} m²", (10, y_offset),
                    font, font_scale, (255, 255, 255), thickness)
        y_offset += 25
    
    # QC status
    qc_color = (0, 255, 0) if qc_status == 'VERIFIABLE' else (0, 165, 255)
    cv2.putText(overlay, f"QC: {qc_status}", (10, y_offset),
                font, font_scale, qc_color, thickness)
    
    # Blend overlay with original (semi-transparent)
    alpha = 0.6
    result = cv2.addWeighted(overlay, alpha, image, 1 - alpha, 0)
    
    # Save artifact
    artifact_filename = f"{sample_id}_artifact.png"
    artifact_path = output_dir / artifact_filename
    cv2.imwrite(str(artifact_path), result)
    
    return str(artifact_path)

