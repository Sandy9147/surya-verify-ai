"""
SuryaVerify AI - Web UI Application
Streamlit-based user interface for rooftop solar verification
"""

import streamlit as st
import pandas as pd
import json
import os
from pathlib import Path
from datetime import datetime
import sys

# Add pipeline_code to path for imports
pipeline_code_path = Path(__file__).parent / "pipeline_code"
if str(pipeline_code_path) not in sys.path:
    sys.path.insert(0, str(pipeline_code_path))

# Import pipeline modules
try:
    from fetch_image import fetch_image
    from infer import infer
    from quantify import quantify
    from qc_check import qc_check
    from utils import create_visual_artifact
except ImportError as e:
    st.error(f"❌ Error importing pipeline modules: {e}")
    st.error("Please ensure all dependencies are installed: `pip install -r requirements.txt`")
    st.stop()

# Page configuration
st.set_page_config(
    page_title="SuryaVerify AI",
    page_icon="☀️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
    <style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        color: #FF6B35;
        text-align: center;
        margin-bottom: 2rem;
    }
    .sub-header {
        font-size: 1.5rem;
        color: #004E89;
        margin-top: 1rem;
        margin-bottom: 1rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .success-box {
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        border-radius: 0.5rem;
        padding: 1rem;
        margin: 1rem 0;
    }
    .error-box {
        background-color: #f8d7da;
        border: 1px solid #f5c6cb;
        border-radius: 0.5rem;
        padding: 1rem;
        margin: 1rem 0;
    }
    </style>
""", unsafe_allow_html=True)

# Initialize session state
if 'processing_results' not in st.session_state:
    st.session_state.processing_results = []
if 'processing_complete' not in st.session_state:
    st.session_state.processing_complete = False
if 'uploaded_file' not in st.session_state:
    st.session_state.uploaded_file = None

def process_single_sample(row_data, sample_id, index, total):
    """Process a single sample and return result"""
    try:
        result = {
            'sample_id': sample_id,
            'status': 'PROCESSING',
            'error': None
        }
        
        # Step 1: Fetch image
        image_path, buffer_radius_sqft = fetch_image(row_data)
        result['image_path'] = image_path
        result['buffer_radius_sqft'] = buffer_radius_sqft
        
        # Step 2: Run inference
        inference_result = infer(image_path, row_data)
        result['inference'] = inference_result
        
        # Step 3: Quantify
        quantification_result = quantify(inference_result, row_data, buffer_radius_sqft)
        result['quantification'] = quantification_result
        
        # Step 4: QC check
        qc_result = qc_check(quantification_result, row_data)
        result['qc'] = qc_result
        
        # Step 5: Create visual artifact
        project_root = Path(__file__).parent
        output_dir = project_root / "prediction_files" / "output"
        output_dir.mkdir(parents=True, exist_ok=True)
        
        artifact_path = create_visual_artifact(
            image_path, inference_result, quantification_result, qc_result,
            sample_id, output_dir
        )
        result['artifact_path'] = artifact_path
        
        # Generate result JSON
        result_json = {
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
            'buffer_radius_sqft': buffer_radius_sqft,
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
        
        # Save JSON
        json_filename = f"{sample_id}_result.json"
        json_path = output_dir / json_filename
        with open(json_path, 'w') as f:
            json.dump(result_json, f, indent=2)
        
        result['json_path'] = str(json_path)
        result['result_json'] = result_json
        result['status'] = 'SUCCESS'
        
        return result
        
    except Exception as e:
        return {
            'sample_id': sample_id,
            'status': 'ERROR',
            'error': str(e),
            'coordinates': {
                'latitude': row_data.get('latitude'),
                'longitude': row_data.get('longitude')
            }
        }

def main():
    # Header
    st.markdown('<h1 class="main-header">☀️ SuryaVerify AI</h1>', unsafe_allow_html=True)
    st.markdown('<p style="text-align: center; font-size: 1.2rem; color: #666;">AI-powered rooftop solar verification system for PM Surya Ghar Yojana</p>', unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.header("📋 Instructions")
        st.markdown("""
        1. **Upload Excel File**: Upload an Excel file with columns:
           - `sample_id` (required)
           - `latitude` (required)
           - `longitude` (required)
        
        2. **Process**: Click "Process Samples" to run verification
        
        3. **View Results**: Results will appear below with:
           - Detection results
           - PV area quantification
           - QC status
           - Visual artifacts
        """)
        
        st.header("📊 Project Info")
        st.info("""
        **SuryaVerify AI** verifies rooftop solar installations using:
        - Satellite imagery analysis
        - AI-powered solar detection
        - PV area quantification
        - Quality control checks
        """)
    
    # Main content area
    tab1, tab2, tab3 = st.tabs(["📤 Upload & Process", "📊 Results", "📈 Statistics"])
    
    with tab1:
        st.markdown('<h2 class="sub-header">Upload Excel File</h2>', unsafe_allow_html=True)
        
        uploaded_file = st.file_uploader(
            "Choose an Excel file (.xlsx)",
            type=['xlsx'],
            help="Upload an Excel file with sample_id, latitude, and longitude columns"
        )
        
        if uploaded_file is not None:
            st.session_state.uploaded_file = uploaded_file
            
            # Read and display preview
            try:
                df = pd.read_excel(uploaded_file)
                st.success(f"✅ File loaded successfully! Found {len(df)} rows.")
                
                # Validate columns
                required_cols = ['sample_id', 'latitude', 'longitude']
                missing_cols = [col for col in required_cols if col not in df.columns]
                
                if missing_cols:
                    st.error(f"❌ Missing required columns: {', '.join(missing_cols)}")
                    st.info(f"Found columns: {', '.join(df.columns)}")
                else:
                    st.info("✅ All required columns present!")
                    
                    # Display preview
                    with st.expander("📋 Preview Data", expanded=True):
                        st.dataframe(df.head(10), use_container_width=True)
                    
                    # Process button
                    if st.button("🚀 Process Samples", type="primary", use_container_width=True):
                        st.session_state.processing_results = []
                        st.session_state.processing_complete = False
                        
                        # Note: We process directly from the uploaded file buffer
                        # No need to save temporarily since we read it into pandas
                        
                        # Process each row
                        progress_bar = st.progress(0)
                        status_text = st.empty()
                        results_container = st.container()
                        
                        all_results = []
                        for index, row in df.iterrows():
                            sample_id = row.get('sample_id', f"sample_{index + 1}")
                            status_text.text(f"Processing {sample_id} ({index + 1}/{len(df)})...")
                            
                            row_data = row.to_dict()
                            result = process_single_sample(row_data, sample_id, index, len(df))
                            all_results.append(result)
                            st.session_state.processing_results.append(result)
                            
                            progress_bar.progress((index + 1) / len(df))
                        
                        # Save summary
                        project_root = Path(__file__).parent
                        output_dir = project_root / "prediction_files" / "output"
                        output_dir.mkdir(parents=True, exist_ok=True)
                        
                        summary_path = output_dir / "summary_results.json"
                        summary_data = [r.get('result_json', r) for r in all_results]
                        with open(summary_path, 'w') as f:
                            json.dump(summary_data, f, indent=2)
                        
                        st.session_state.processing_complete = True
                        status_text.text("✅ Processing complete!")
                        progress_bar.progress(1.0)
                        
                        st.success(f"🎉 Successfully processed {len(df)} samples!")
                        st.balloons()
                            
            except Exception as e:
                st.error(f"❌ Error reading file: {str(e)}")
    
    with tab2:
        st.markdown('<h2 class="sub-header">Processing Results</h2>', unsafe_allow_html=True)
        
        if not st.session_state.processing_results:
            st.info("👆 Upload a file and process samples to see results here.")
        else:
            for idx, result in enumerate(st.session_state.processing_results):
                with st.expander(f"📦 {result.get('sample_id', f'Sample {idx+1}')} - {result.get('status', 'UNKNOWN')}", expanded=(idx == 0)):
                    if result.get('status') == 'SUCCESS':
                        result_json = result.get('result_json', {})
                        
                        # Key metrics
                        col1, col2, col3, col4 = st.columns(4)
                        
                        with col1:
                            has_solar = result_json.get('solar_detection', {}).get('has_solar', False)
                            st.metric("Solar Detected", "✅ Yes" if has_solar else "❌ No")
                        
                        with col2:
                            confidence = result_json.get('solar_detection', {}).get('confidence_score', 0.0)
                            st.metric("Confidence", f"{confidence:.1%}")
                        
                        with col3:
                            qc_status = result_json.get('qc_status', 'UNKNOWN')
                            st.metric("QC Status", qc_status)
                        
                        with col4:
                            pv_area = result_json.get('pv_area', {}).get('area_sqft', 0.0)
                            st.metric("PV Area", f"{pv_area:.1f} sq.ft")
                        
                        # Images
                        col_img1, col_img2 = st.columns(2)
                        
                        with col_img1:
                            if result.get('image_path') and os.path.exists(result['image_path']):
                                st.image(result['image_path'], caption="Original Image", use_container_width=True)
                        
                        with col_img2:
                            if result.get('artifact_path') and os.path.exists(result['artifact_path']):
                                st.image(result['artifact_path'], caption="Visual Artifact", use_container_width=True)
                        
                        # Detailed information
                        st.markdown("### 📍 Coordinates")
                        coords = result_json.get('coordinates', {})
                        st.write(f"**Latitude:** {coords.get('latitude', 'N/A')}")
                        st.write(f"**Longitude:** {coords.get('longitude', 'N/A')}")
                        
                        st.markdown("### 🔍 Detection Details")
                        detection = result_json.get('solar_detection', {})
                        st.json(detection)
                        
                        st.markdown("### 📏 PV Area Details")
                        pv_info = result_json.get('pv_area', {})
                        st.json(pv_info)
                        
                        st.markdown("### ✅ QC Details")
                        qc_info = {
                            'qc_status': result_json.get('qc_status'),
                            'qc_score': result_json.get('qc_score'),
                            'qc_flags': result_json.get('qc_flags', []),
                            'warnings': result_json.get('warnings', [])
                        }
                        st.json(qc_info)
                        
                        # Download JSON
                        if result.get('json_path'):
                            with open(result['json_path'], 'r') as f:
                                json_data = f.read()
                            st.download_button(
                                label="📥 Download JSON Result",
                                data=json_data,
                                file_name=f"{result.get('sample_id')}_result.json",
                                mime="application/json",
                                key=f"download_{idx}"
                            )
                    
                    else:
                        st.error(f"❌ Error: {result.get('error', 'Unknown error')}")
                        st.json(result)
            
            # Download all results
            if st.session_state.processing_complete:
                project_root = Path(__file__).parent
                summary_path = project_root / "prediction_files" / "output" / "summary_results.json"
                
                if summary_path.exists():
                    with open(summary_path, 'r') as f:
                        summary_data = f.read()
                    st.download_button(
                        label="📥 Download All Results (JSON)",
                        data=summary_data,
                        file_name="summary_results.json",
                        mime="application/json",
                        use_container_width=True
                    )
    
    with tab3:
        st.markdown('<h2 class="sub-header">Statistics</h2>', unsafe_allow_html=True)
        
        if not st.session_state.processing_results:
            st.info("👆 Process samples to see statistics here.")
        else:
            results = st.session_state.processing_results
            successful = [r for r in results if r.get('status') == 'SUCCESS']
            errors = [r for r in results if r.get('status') == 'ERROR']
            
            # Overall statistics
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Total Samples", len(results))
            
            with col2:
                st.metric("Successful", len(successful), delta=f"{len(successful)/len(results)*100:.1f}%")
            
            with col3:
                st.metric("Errors", len(errors), delta=f"-{len(errors)}" if errors else None)
            
            with col4:
                has_solar_count = sum(1 for r in successful 
                                    if r.get('result_json', {}).get('solar_detection', {}).get('has_solar', False))
                st.metric("Solar Detected", has_solar_count)
            
            if successful:
                # Solar detection statistics
                st.markdown("### ☀️ Solar Detection Statistics")
                confidences = [r.get('result_json', {}).get('solar_detection', {}).get('confidence_score', 0.0) 
                             for r in successful]
                if confidences:
                    col1, col2 = st.columns(2)
                    with col1:
                        st.metric("Avg Confidence", f"{sum(confidences)/len(confidences):.1%}")
                    with col2:
                        st.metric("Max Confidence", f"{max(confidences):.1%}")
                
                # PV Area statistics
                st.markdown("### 📏 PV Area Statistics")
                pv_areas = [r.get('result_json', {}).get('pv_area', {}).get('area_sqft', 0.0) 
                           for r in successful]
                if pv_areas:
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Total PV Area", f"{sum(pv_areas):.1f} sq.ft")
                    with col2:
                        st.metric("Avg PV Area", f"{sum(pv_areas)/len(pv_areas):.1f} sq.ft")
                    with col3:
                        st.metric("Max PV Area", f"{max(pv_areas):.1f} sq.ft")
                
                # QC Statistics
                st.markdown("### ✅ QC Status Statistics")
                qc_statuses = [r.get('result_json', {}).get('qc_status', 'UNKNOWN') 
                             for r in successful]
                qc_counts = pd.Series(qc_statuses).value_counts()
                st.bar_chart(qc_counts)
                
                # QC Score statistics
                qc_scores = [r.get('result_json', {}).get('qc_score', 0.0) 
                           for r in successful]
                if qc_scores:
                    col1, col2 = st.columns(2)
                    with col1:
                        st.metric("Avg QC Score", f"{sum(qc_scores)/len(qc_scores):.3f}")
                    with col2:
                        st.metric("Min QC Score", f"{min(qc_scores):.3f}")

if __name__ == "__main__":
    main()
