# SuryaVerify AI

AI-powered rooftop solar verification system for PM Surya Ghar Yojana.

## Installation

```bash
pip install -r requirements.txt
```

## How to Run

### Option 1: Web UI (Recommended)

Launch the interactive web interface:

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

The UI will open in your browser at `http://localhost:8501`

### Option 2: Command Line

Run the pipeline directly from command line:

```bash
python pipeline_code/main.py
```

Or specify a custom Excel file:
```bash
python pipeline_code/main.py path/to/your/file.xlsx
```

## Features

- 📤 **Upload Excel Files**: Easy file upload interface
- 🔍 **Solar Detection**: AI-powered rooftop solar panel detection
- 📏 **PV Area Quantification**: Automatic area calculation
- ✅ **Quality Control**: QC checks and verification status
- 📊 **Statistics Dashboard**: Comprehensive analytics
- 📥 **Download Results**: Export JSON results and visual artifacts

## Input Format

Excel file must contain the following columns:
- `sample_id` (required): Unique identifier for each sample
- `latitude` (required): Latitude coordinate
- `longitude` (required): Longitude coordinate

## Output

Results are saved in `prediction_files/output/`:
- JSON result files for each sample
- Visual artifacts (annotated images)
- Summary results JSON