import subprocess
import time
import sys
import os
import signal

def run_system():
    # Get the root directory
    root_dir = os.path.dirname(os.path.abspath(__file__))
    frontend_dir = os.path.join(root_dir, 'frontend')
    
    print(f"Root Directory: {root_dir}")
    print(f"Frontend Directory: {frontend_dir}")

    # Determine python executable - ALWAYS use venv if available
    venv_python = os.path.join(root_dir, '.venv', 'Scripts', 'python.exe')
    if os.path.exists(venv_python):
        python_exec = venv_python
        print(f"Using Python from virtual environment: {python_exec}")
    else:
        python_exec = sys.executable
        print(f"WARNING: Virtual environment not found. Using system Python: {python_exec}")
        print(f"Please create a virtual environment and install dependencies:")
        print(f"  python -m venv .venv")
        print(f"  .venv\\Scripts\\Activate")
        print(f"  pip install -r requirements.txt")

    # Start Backend
    print("[RUNNER] Starting Backend...")
    backend_process = subprocess.Popen(
        [python_exec, "-m", "backend.main"],
        cwd=root_dir,
        shell=False # Use False to keep it in the same console group if possible
    )

    # Start Frontend
    print("[RUNNER] Starting Frontend...")
    # On Windows, 'npm' is a batch file, so shell=True is often needed or use 'npm.cmd'
    npm_cmd = "npm.cmd" if os.name == 'nt' else "npm"
    frontend_process = subprocess.Popen(
        [npm_cmd, "run", "dev", "--", "--host"],
        cwd=frontend_dir,
        shell=False
    )

    print("\n[RUNNER] System is running!")
    print("[RUNNER] Press Ctrl+C to stop both servers.\n")

    try:
        while True:
            time.sleep(1)
            # Check if processes are still alive
            if backend_process.poll() is not None:
                print("[RUNNER] Backend process ended unexpectedly.")
                break
            if frontend_process.poll() is not None:
                print("[RUNNER] Frontend process ended unexpectedly.")
                break
    except KeyboardInterrupt:
        print("\n[RUNNER] Stopping system...")
    finally:
        # Terminate processes
        if backend_process.poll() is None:
            print("[RUNNER] Terminating Backend...")
            backend_process.terminate()
            try:
                backend_process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                backend_process.kill()

        if frontend_process.poll() is None:
            print("[RUNNER] Terminating Frontend...")
            # On Windows, terminating a shell=True process might not kill children. 
            # But since we use shell=False for npm.cmd, it should work better.
            frontend_process.terminate()
            try:
                frontend_process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                frontend_process.kill()
        
        print("[RUNNER] Cleanup complete.")

if __name__ == "__main__":
    run_system()
