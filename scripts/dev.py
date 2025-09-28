#!/usr/bin/env python3
"""Development server launcher."""
import os
import sys
import subprocess
from pathlib import Path


def main():
    """Run the development server with hot reload."""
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

    print("🚀 Starting Teams RAG Bot in development mode...")
    print(f"📁 Project root: {project_root}")
    print(f"🐍 Python path includes: {src_path}")

    # Run uvicorn with reload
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
            "--reload",
            "--reload-dir",
            "src",
        ],
        env=env,
    )


if __name__ == "__main__":
    main()
