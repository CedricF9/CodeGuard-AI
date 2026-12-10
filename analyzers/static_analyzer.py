
import subprocess
import tempfile
import json
import sys
import os


def analyze_code(code):
    # Check whether the user submitted code
    if not code.strip():
        return {
            "success": False,
            "findings": [],
            "error": "No code was provided."
        }

    try:
        # Create a temporary directory
        with tempfile.TemporaryDirectory() as temp_dir:
            file_path = os.path.join(
                temp_dir, "submitted_code.py"
            )

            # Save the submitted Python code
            with open(file_path, "w", encoding="utf-8") as file:
                file.write(code)

            # Run Pylint on the submitted code
            result = subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "pylint",
                    "--output-format=json",
                    "--score=n",
                    "--reports=n",
                    file_path
                ],
                capture_output=True,
                text=True,
                timeout=30,
                cwd=temp_dir
            )

            # Check for analysis failures
            if result.returncode < 0 or result.returncode & 32:
                raise RuntimeError("Pylint could not complete analysis.")

            # Convert Pylint output into Python data
            findings = json.loads(result.stdout)

            return {
                "success": True,
                "findings": findings,
                "error": None
            }

    except Exception as error:
        return {
            "success": False,
            "findings": [],
            "error": str(error)
        }
