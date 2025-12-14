"""
QC Check Module - SuryaVerify AI
Performs quality control checks and determines VERIFIABLE vs NOT_VERIFIABLE status
"""

import cv2
import numpy as np
from typing import Dict, Any, List
from pathlib import Path


def qc_check(quantification_result: Dict[str, Any], row_data: Dict) -> Dict[str, Any]:
    """
    Performs quality control checks on quantification results
    
    Determines QC status:
    - VERIFIABLE: Clear visual evidence of presence or absence
    - NOT_VERIFIABLE: Insufficient evidence due to shadows, occlusion, low resolution, or stale imagery
    
    Args:
        quantification_result: Dictionary containing quantified results from quantify()
        row_data: Dictionary containing row data from Excel
        
    Returns:
        Dictionary containing QC check results:
        {
            'qc_status': 'VERIFIABLE' or 'NOT_VERIFIABLE',
            'qc_flags': List[str],
            'qc_score': float (0.0 to 1.0),
            'warnings': List[str],
            'errors': List[str],
            'image_quality': dict
        }
    """
    print(f"  Performing QC check")
    
    inference_result = quantification_result.get('inference_result', {})
    image_path = inference_result.get('image_path', '')
    image_metadata = inference_result.get('image_metadata', {})
    confidence = inference_result.get('confidence_score', 0.0)
    
    qc_flags = []
    warnings = []
    errors = []
    
    # Check image quality
    image_quality = _assess_image_quality(image_path, image_metadata)
    
    # QC Checks
    # 1. Image resolution check
    width = image_metadata.get('width', 0)
    height = image_metadata.get('height', 0)
    if width < 512 or height < 512:
        qc_flags.append('LOW_RESOLUTION')
        warnings.append(f"Image resolution is low: {width}x{height}")
    
    # 2. Confidence threshold check
    if confidence < 0.3:
        qc_flags.append('LOW_CONFIDENCE')
        warnings.append(f"Low confidence score: {confidence:.3f}")
    
    # 3. Shadow/occlusion check (basic heuristic)
    if image_quality.get('shadow_coverage', 0) > 0.3:
        qc_flags.append('HIGH_SHADOW_COVERAGE')
        warnings.append(f"High shadow coverage: {image_quality['shadow_coverage']:.1%}")
    
    # 4. Image brightness check
    if image_quality.get('brightness', 0.5) < 0.2:
        qc_flags.append('LOW_BRIGHTNESS')
        warnings.append("Image appears too dark")
    elif image_quality.get('brightness', 0.5) > 0.9:
        qc_flags.append('HIGH_BRIGHTNESS')
        warnings.append("Image appears overexposed")
    
    # Determine QC status
    # VERIFIABLE if: good resolution, reasonable confidence, acceptable image quality
    is_verifiable = (
        width >= 512 and height >= 512 and
        confidence >= 0.3 and
        image_quality.get('shadow_coverage', 0) < 0.4 and
        image_quality.get('brightness', 0.5) > 0.2 and
        image_quality.get('brightness', 0.5) < 0.9
    )
    
    qc_status = 'VERIFIABLE' if is_verifiable else 'NOT_VERIFIABLE'
    
    # Calculate QC score (0.0 to 1.0)
    qc_score = _calculate_qc_score(image_quality, confidence, width, height)
    
    qc_result = {
        'qc_status': qc_status,
        'qc_flags': qc_flags,
        'qc_score': round(qc_score, 3),
        'warnings': warnings,
        'errors': errors,
        'image_quality': image_quality,
        'quantification_result': quantification_result
    }
    
    print(f"  QC Status: {qc_status} (score: {qc_score:.3f})")
    
    return qc_result


def _assess_image_quality(image_path: str, image_metadata: Dict) -> Dict[str, float]:
    """
    Assesses image quality metrics
    
    Returns:
        Dictionary with quality metrics:
        {
            'brightness': float (0.0 to 1.0),
            'shadow_coverage': float (0.0 to 1.0),
            'contrast': float
        }
    """
    try:
        image = cv2.imread(image_path)
        if image is None:
            return {'brightness': 0.5, 'shadow_coverage': 0.0, 'contrast': 0.5}
        
        # Convert to grayscale
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Brightness (mean pixel value normalized)
        brightness = np.mean(gray) / 255.0
        
        # Shadow detection (dark regions)
        # Threshold for shadows (pixels < 50)
        shadow_mask = gray < 50
        shadow_coverage = np.sum(shadow_mask) / gray.size
        
        # Contrast (standard deviation)
        contrast = np.std(gray) / 255.0
        
        return {
            'brightness': float(brightness),
            'shadow_coverage': float(shadow_coverage),
            'contrast': float(contrast)
        }
    except Exception:
        return {'brightness': 0.5, 'shadow_coverage': 0.0, 'contrast': 0.5}


def _calculate_qc_score(image_quality: Dict, confidence: float, width: int, height: int) -> float:
    """
    Calculates overall QC score (0.0 to 1.0)
    """
    # Resolution score (normalized to 0-1)
    resolution_score = min(width * height / (1024 * 1024), 1.0)
    
    # Brightness score (optimal around 0.5)
    brightness = image_quality.get('brightness', 0.5)
    brightness_score = 1.0 - abs(brightness - 0.5) * 2
    
    # Shadow score (lower is better)
    shadow_coverage = image_quality.get('shadow_coverage', 0.0)
    shadow_score = max(0, 1.0 - shadow_coverage * 2)
    
    # Confidence score
    confidence_score = confidence
    
    # Weighted average
    qc_score = (
        resolution_score * 0.2 +
        brightness_score * 0.2 +
        shadow_score * 0.3 +
        confidence_score * 0.3
    )
    
    return max(0.0, min(1.0, qc_score))

