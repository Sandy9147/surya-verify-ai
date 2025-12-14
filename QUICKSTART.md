# Quick Start Guide - SuryaVerify AI UI

## Installation

1. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Launch the UI:**

   **Windows:**
   ```bash
   run_ui.bat
   ```
   
   **Linux/Mac:**
   ```bash
   chmod +x run_ui.sh
   ./run_ui.sh
   ```
   
   **Or directly:**
   ```bash
   streamlit run app.py
   ```

3. **Open Browser:**
   The UI will automatically open at `http://localhost:8501`

## Using the UI

### Step 1: Upload Excel File
- Click on "Upload & Process" tab
- Upload an Excel file (.xlsx) with columns:
  - `sample_id` (required)
  - `latitude` (required)  
  - `longitude` (required)

### Step 2: Process Samples
- Review the data preview
- Click "🚀 Process Samples" button
- Wait for processing to complete (progress bar will show status)

### Step 3: View Results
- Go to "Results" tab to see:
  - Detection results for each sample
  - Visual artifacts (annotated images)
  - Detailed JSON data
  - Download individual results

### Step 4: Check Statistics
- Go to "Statistics" tab to see:
  - Overall processing statistics
  - Solar detection metrics
  - PV area statistics
  - QC status distribution

## Features

✅ **File Upload**: Drag and drop Excel files  
✅ **Real-time Processing**: See progress as samples are processed  
✅ **Visual Results**: View original images and annotated artifacts  
✅ **Detailed Metrics**: Comprehensive detection and QC information  
✅ **Export Results**: Download JSON results for each sample  
✅ **Statistics Dashboard**: Analytics and summary statistics  

## Troubleshooting

**Issue: Module not found errors**
- Solution: Run `pip install -r requirements.txt`

**Issue: Port 8501 already in use**
- Solution: Change port in `.streamlit/config.toml` or kill the existing process

**Issue: Excel file not loading**
- Solution: Ensure file has `.xlsx` extension and required columns

**Issue: ESRI API errors**
- Solution: The system will automatically use test images as fallback

## Support

For issues or questions, check the main README.md file.
