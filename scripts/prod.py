#!/usr/bin/env python3
"""Production server launcher."""
import os
import sys
import subprocess
from pathlib import Path


def main():
    """Run the production server with optimizations."""
    # Set up Python path to include src
    project_root = Path(__file__).parent.parent
    src_path = project_root / "src"

    # Add src to Python path
    env = os.environ.copy()
    current_pythonpath = env.get("PYTHONPATH", "")
    if current_pythonpath:
        env["PYTHONPATH"] = f"{src_path}{os.pathsep}{current_pythonpath}"
    else:
        env["PYTHONPATH"] = str(src_path)

    # Change to project root
    os.chdir(project_root)

    # Set production environment variables
    env["LOG_LEVEL"] = env.get("LOG_LEVEL", "WARNING")

    print("🚀 Starting Teams RAG Bot in production mode...")
    print(f"📁 Project root: {project_root}")
    print(f"🐍 Python path includes: {src_path}")

    # Run uvicorn for production
    subprocess.run(
        [
            sys.executable,
            "-m",
            "uvicorn",
            "app.main:app",
            "--host",
            "0.0.0.0",
            "--port",
            "8000",
            "--workers",
            "4",
            "--access-log",
        ],
        env=env,
    )


if __name__ == "__main__":
    main()
