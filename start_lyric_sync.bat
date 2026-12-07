@echo off
setlocal
cd /d "%~dp0"

echo ====================================================
echo  Oscil Studio - Local AI Lyric Sync Helper
echo ====================================================

if not exist ".venv\Scripts\python.exe" (
  echo [1/4] Creating dedicated .venv...
  python -m venv .venv
  if errorlevel 1 (
    echo ERROR: Failed to create virtual environment. Make sure Python 3.10+ is installed.
    pause
    exit /b 1
  )
)

call ".venv\Scripts\activate.bat"

python -c "import torch, torchaudio, demucs, whisper, stable_whisper, soundfile, numpy, fastapi, uvicorn, multipart, imageio_ffmpeg" >nul 2>&1
if errorlevel 1 (
  echo [2/4] Installing Demucs + stable-ts dependencies into .venv ^(first run only^)...
  python -m pip install --upgrade pip setuptools wheel
  echo Attempting CUDA PyTorch ^(cu128^) install...
  python -m pip install torch torchaudio --index-url https://download.pytorch.org/whl/cu128
  if errorlevel 1 (
    echo CUDA wheel unavailable for this setup; falling back to CPU PyTorch...
    python -m pip install torch torchaudio
  )
  python -m pip install fastapi "uvicorn[standard]" python-multipart numpy soundfile demucs openai-whisper stable-ts imageio-ffmpeg
  if errorlevel 1 (
    echo ERROR: Dependency installation failed.
    pause
    exit /b 1
  )
)

echo [3/4] Verifying ffmpeg availability...
where ffmpeg >nul 2>&1
if errorlevel 1 (
  python -c "import imageio_ffmpeg, os, sys; exe = imageio_ffmpeg.get_ffmpeg_exe(); sys.exit(0 if exe and os.path.isfile(exe) else 1)" >nul 2>&1
  if errorlevel 1 (
    echo ERROR: ffmpeg not found on PATH and imageio-ffmpeg binary is unavailable.
    pause
    exit /b 1
  )
)

if "%OSCIL_SYNC_PORT%"=="" set OSCIL_SYNC_PORT=8787
echo [4/4] Starting Oscil AI Lyric Sync server at http://127.0.0.1:%OSCIL_SYNC_PORT% ...
python lyric_sync_server.py
pause
