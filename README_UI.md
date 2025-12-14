# SuryaVerify AI - UI Setup & Troubleshooting

## ✅ Server Status

The Streamlit server is now **running and responding** on port 8501!

## Quick Start

### Method 1: Use run_ui.bat (Recommended)
```bash
run_ui.bat
```
This will:
- Check Python and Streamlit installation
- Start the server
- Automatically open your browser

### Method 2: Manual Start
```bash
streamlit run app.py
```

### Method 3: Use start_ui.bat (With auto-browser)
```bash
start_ui.bat
```

## Troubleshooting

### Issue: "localhost refused to connect"

**Solution 1: Wait for server to start**
- The server needs 5-10 seconds to initialize
- Wait a moment and refresh your browser

**Solution 2: Check if server is running**
```powershell
netstat -ano | findstr :8501
```
If you see output, the server is running. If not, start it with `run_ui.bat`

**Solution 3: Check for port conflicts**
```powershell
# Kill any existing Streamlit processes
taskkill /F /IM python.exe
```
Then restart with `run_ui.bat`

**Solution 4: Test server response**
```powershell
.\test_server.ps1
```

### Issue: "Module not found"

**Solution:**
```bash
pip install -r requirements.txt
```

### Issue: Browser doesn't open automatically

**Solution:**
1. Wait 5-10 seconds after starting the server
2. Manually open: http://localhost:8501
3. Or run: `start http://localhost:8501`

## Server Status Check

Run this PowerShell command to test if the server is responding:
```powershell
.\test_server.ps1
```

Or manually test:
```powershell
Invoke-WebRequest -Uri "http://localhost:8501" -UseBasicParsing
```

## Port Configuration

Default port: **8501**

To change the port, edit `.streamlit/config.toml`:
```toml
[server]
port = 8501  # Change this to your desired port
```

## Stopping the Server

1. **In the terminal window**: Press `Ctrl+C`
2. **Or kill the process**:
   ```powershell
   taskkill /F /IM python.exe
   ```

## Current Status

✅ Streamlit installed: Version 1.52.1  
✅ Server port: 8501  
✅ Server address: 0.0.0.0 (accessible from all interfaces)  
✅ CORS: Enabled  

## Next Steps

1. Open http://localhost:8501 in your browser
2. Upload an Excel file with sample_id, latitude, longitude columns
3. Click "Process Samples" to run verification
4. View results in the Results tab
5. Check statistics in the Statistics tab

## Support

If you continue to experience issues:
1. Check the terminal/console for error messages
2. Verify all dependencies are installed: `pip install -r requirements.txt`
3. Try restarting the server
4. Check Windows Firewall settings if accessing from another machine
