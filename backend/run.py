#!/usr/bin/env python3
"""
Run the FastAPI backend with UV
"""
import subprocess
import sys
from pathlib import Path

def main():
    """Run the backend with UV"""
    backend_dir = Path(__file__).parent
    
    try:
        # Run with UV
        cmd = ["uv", "run", "python", "web_interface.py"]
        print(f"🚀 Starting backend with UV in {backend_dir}")
        subprocess.run(cmd, cwd=backend_dir, check=True)
    except subprocess.CalledProcessError as e:
        print(f"❌ Error running backend: {e}")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n👋 Backend stopped")
        sys.exit(0)

if __name__ == "__main__":
    main()
