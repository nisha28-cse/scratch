import os
import sys
import subprocess
import time
import signal
import shutil

def check_dependencies():
    """Checks if required packages are installed, otherwise prints a helpful message."""
    print("[*] Validating python dependencies...")
    try:
        import fastapi
        import uvicorn
        import streamlit
        import sqlalchemy
        import sklearn
        import pandas
        import numpy
        import nltk
        import spacy
        import requests
        import dotenv
        print("[+] Python dependencies validated successfully.")
    except ImportError as e:
        missing_module = str(e).split("'")[-2] if "'" in str(e) else str(e)
        print(f"[-] Missing library: {missing_module}")
        print("[!] Please run: pip install -r requirements.txt")
        sys.exit(1)

def setup_nlp_models():
    """Downloads SpaCy and NLTK language models if they aren't already downloaded."""
    print("[*] Setting up NLP models...")
    
    # 1. NLTK VADER lexicon
    try:
        from nltk.sentiment.vader import SentimentIntensityAnalyzer
        # Try initializing to verify it's downloaded
        SentimentIntensityAnalyzer()
        print("[+] NLTK VADER lexicon is ready.")
    except Exception:
        print("[*] Downloading NLTK VADER lexicon...")
        import nltk
        nltk.download('vader_lexicon', quiet=True)
        print("[+] NLTK VADER downloaded successfully.")
        
    # 2. SpaCy en_core_web_sm
    try:
        import spacy
        spacy.load("en_core_web_sm")
        print("[+] SpaCy English model is ready.")
    except Exception:
        print("[*] Downloading SpaCy English model ('en_core_web_sm')...")
        # Run spacy download command
        subprocess.check_call([sys.executable, "-m", "spacy", "download", "en_core_web_sm"])
        print("[+] SpaCy model downloaded successfully.")

def ensure_folders():
    """Ensure data/models folder exists for explicit model saving."""
    os.makedirs(os.path.join("data", "models"), exist_ok=True)
    print("[+] Verified 'data/models/' directory exists.")

def launch_services():
    """Spawns backend and frontend servers and monitors them."""
    print("\n" + "="*50)
    print("  LAUNCHING SOCIAL MEDIA LEAD INTELLIGENCE SYSTEM")
    print("="*50 + "\n")
    
    processes = []
    
    # Detect the python executable inside virtualenv or system python
    python_exe = sys.executable
    
    # 1. Launch FastAPI Backend
    print("[*] Starting FastAPI backend on http://127.0.0.1:8000 ...")
    backend_cmd = [
        python_exe, "-m", "uvicorn", "backend.main:app", 
        "--host", "127.0.0.1", 
        "--port", "8000",
        "--reload"
    ]
    # On Windows, we use shell=False, but need a custom process group to kill it cleanly.
    backend_proc = subprocess.Popen(
        backend_cmd, 
        stdout=None, 
        stderr=None
    )
    processes.append(("Backend", backend_proc))
    
    # Wait briefly for the backend to start up and initialize database/models
    time.sleep(3)
    
    # 2. Launch Streamlit Frontend
    print("[*] Starting Streamlit frontend dashboard on http://localhost:8501 ...")
    frontend_cmd = [
        python_exe, "-m", "streamlit", "run", "frontend/app.py",
        "--server.port", "8501"
    ]
    frontend_proc = subprocess.Popen(
        frontend_cmd,
        stdout=None,
        stderr=None
    )
    processes.append(("Frontend", frontend_proc))
    
    print("\n[+] Both services are running.")
    print("[!] Press Ctrl+C to stop both servers.")
    print("-" * 50)
    
    try:
        # Keep launcher running and monitor processes
        while True:
            for name, proc in processes:
                exit_code = proc.poll()
                if exit_code is not None:
                    print(f"\n[-] {name} process exited with code {exit_code}.")
                    raise KeyboardInterrupt
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n[*] Stopping all services...")
        for name, proc in processes:
            print(f"[*] Terminating {name}...")
            try:
                proc.terminate()
                proc.wait(timeout=3)
            except subprocess.TimeoutExpired:
                print(f"[*] Force killing {name}...")
                proc.kill()
            except Exception as e:
                print(f"Error terminating {name}: {e}")
        print("[+] Cleanup complete. Goodbye!")

if __name__ == "__main__":
    # Ensure current working directory is the project directory
    project_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(project_dir)
    sys.path.append(project_dir)
    
    check_dependencies()
    setup_nlp_models()
    ensure_folders()
    launch_services()
