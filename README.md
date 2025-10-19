# Screen Recorder Pro 🎥

A lightweight, Python-based desktop application for full-screen recording on Windows with pause/resume and auto-hide while recording.

## Table of Contents
- Overview
- Features
- Requirements
- Quick Start
- Recommended Setup (virtual environment)
- Usage
- Settings
- Output & Files
- Troubleshooting
- Performance Tips
- Project Structure
- Architecture Overview
- Limitations
- Roadmap
- License

## Overview
Screen Recorder Pro captures your entire screen to a video file using PyAutoGUI for screenshots and OpenCV for encoding. The app minimizes itself during recording so the UI is not captured.

## Features
- High-quality full-screen recording
- Auto-hide window during recording (minimizes to taskbar)
- Pause/Resume recording without creating multiple files
- Adjustable FPS (10–60)
- Multiple codecs (XVID, MJPG, MP4V)
- Custom output directory (defaults to Videos folder)
- Timestamped filenames to avoid overwrites

## Requirements
- Windows 10/11
- Python 3.10+ (tested with 3.13)
- Packages: pyautogui, opencv-python, pillow

## Quick Start
From the project directory:

```powershell
# Install dependencies
pip install -r requirements.txt

# Run the app
python screen_recorder.py
```

Or double‑click `run_recorder.bat` in File Explorer.

## Recommended Setup (virtual environment)
To avoid package conflicts, use a virtual environment:

```powershell
# Create venv (Windows PowerShell)
python -m venv .venv

# Activate
. .\.venv\Scripts\Activate.ps1

# Install deps
pip install -r requirements.txt

# Run
python screen_recorder.py
```

To deactivate later:

```powershell
Deactivate
```

## Usage
1. Launch the app.
2. Optionally adjust FPS, choose a codec, and set the save location.
3. Click "Start Recording" → the window minimizes automatically.
4. To pause/resume, click the app icon on the taskbar and use the Pause/Resume button.
5. Click "Stop Recording" → a dialog shows the saved file path.

### Controls
- Start: Begin recording (auto-minimize)
- Pause: Temporarily stop (window is restored)
- Resume: Continue recording (auto-minimize again)
- Stop: Save recording and show success dialog

## Settings
- FPS: 10–60. Higher = smoother but larger files/CPU.
- Codec:
  - XVID: Good balance (recommended)
  - MJPG: Larger file, simpler compression
  - MP4V: MP4-compatible codec via AVI container
- Save to: Choose destination folder (default: `%USERPROFILE%\Videos`).

## Output & Files
- Filenames: `screen_recording_YYYYMMDD_HHMMSS.avi`
- Container: AVI
- Location (default): `%USERPROFILE%\Videos`

## Troubleshooting
### Python not found when launching
Ensure Python is installed and available on PATH, or run using the full interpreter path.

### App window appears in recording
The app auto-minimizes at start and after resume. If it appears briefly, wait ~0.3s after minimize before interacting.

### High CPU usage or stutter
- Reduce FPS (e.g., 15–20)
- Close other intensive apps
- Use XVID instead of MJPG

### Output file not created
- Verify write permissions to the selected folder
- Ensure sufficient disk space
- Try a different codec

## Performance Tips
- 20–30 FPS is a good balance for tutorials and general use
- Use 60 FPS only when necessary (gaming/high motion)
- Keep recordings shorter or split into parts for easier handling

## Project Structure
```
Screen Recorder/
├─ screen_recorder.py        # Main application entry (GUI + recorder)
├─ requirements.txt          # Dependencies
├─ run_recorder.bat          # Windows launcher
└─ README.md                 # This file
```

## Architecture Overview
- GUI: Tkinter (ttk for styling)
- Capture: PyAutoGUI (screenshot to numpy array)
- Encoding: OpenCV VideoWriter (BGR frames, selected codec)
- Concurrency: Background thread for capture loop, Tkinter main thread for UI
- State management: Internal flags/state; refactor-friendly design

## Limitations
- Captures the entire primary screen (no region/window selection)
- No audio capture (microphone/system) in this version
- Output container is AVI (MP4 may require additional tooling)

## Roadmap
- Region/window selection
- Multi-monitor selection
- Microphone/system audio recording
- MP4 output with hardware acceleration
- Global hotkeys for start/stop/pause

## License
This project is licensed under the MIT License. See the [LICENSE](./LICENSE) file for details.
