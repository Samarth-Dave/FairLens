#!/usr/bin/env python3
"""
Quick development start script.
Run: python dev.py
"""
import subprocess, sys, pathlib

ROOT = pathlib.Path(__file__).parent
BACKEND = ROOT / "backend"
FRONTEND = ROOT / "frontend"

def run_backend():
    subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "app.main:app", "--reload", "--port", "8080"],
        cwd=BACKEND,
    )

def run_frontend():
    subprocess.Popen(["npm", "run", "dev"], cwd=FRONTEND, shell=True)

if __name__ == "__main__":
    print("Starting FairLens development servers...")
    print("Backend  → http://localhost:8080")
    print("Frontend → http://localhost:5173")
    print("API Docs → http://localhost:8080/docs\n")
    run_backend()
    run_frontend()
    input("Press Enter to stop...\n")
