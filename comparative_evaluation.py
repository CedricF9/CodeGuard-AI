import csv
import json
import time
from pathlib import Path

from analyzers.static_analyzer import analyze_code
from analyzers.ai_analyzer import analyze_ai
from analyzers.hybrid_analyzer import analyze_hybrid


# Location of the sample programs
BASE_DIR = Path(__file__).resolve().parent
SAMPLE_FOLDER = BASE_DIR / "sample_code"

# Known bugs in the evaluation dataset
expected_bugs = {
    "01_undefined_variable.py": "Undefined variable",
    "02_syntax_error.py": "Syntax error",
    "03_division_by_zero.py": "Division by zero",
    "04_incorrect_discount.py": "Incorrect discount calculation",
    "05_index_error.py": "Invalid list index",
    "06_type_error.py": "Incompatible data types",
    "07_unsafe_eval.py": "Unsafe eval usage",
    "08_off_by_one.py": "Off-by-one logic error",
    "09_correct_math.py": "No bug",
    "10_correct_average.py": "No bug"
}

# Available analysis methods
analyzers = {
    "Static": analyze_code,
    "AI": analyze_ai,
    "Hybrid": analyze_hybrid
}


def run_evaluation():
    results = []

    missing_files = [
        name for name in expected_bugs
        if not (SAMPLE_FOLDER / name).is_file()
    ]

    if missing_files:
        print("Missing sample files:", missing_files)
        return

    total_tests = len(expected_bugs) * len(analyzers)
    completed = 0

    print("=" * 60)
    print("CODEGUARD AI - COMPARATIVE EVALUATION")
    print("=" * 60)

    for filename, expected_bug in expected_bugs.items():

        file_path = SAMPLE_FOLDER / filename
        code = file_path.read_text(encoding="utf-8")

        print(f"\nProgram: {filename}")
        print(f"Expected issue: {expected_bug}")

        for mode, analyzer in analyzers.items():

            print(f"Running {mode} analysis...")

            start_time = time.perf_counter()

            try:
                result = analyzer(code)

            except Exception as error:
                result = {
                    "success": False,
                    "findings": [],
                    "error": type(error).__name__
                }

            elapsed_time = time.perf_counter() - start_time

            findings = result.get("findings", [])

            errors = result.get("errors", [])

            if result.get("error"):
                errors = errors + [result["error"]]

            if not result.get("success"):
                status = "Failed"

            elif errors:
                status = "Partial"

            else:
                status = "Completed"

            record = {
                "Program": filename,
                "Expected Bug": expected_bug,
                "Analysis Mode": mode,
                "Status": status,
                "Processing Time": round(elapsed_time, 4),
                "Total Findings": len(findings),
                "Expected Bug Detected": "Pending Review",
                "False Positive": "Pending Review",
                "Explanation Quality": "Pending Review",
                "Findings": findings,
                "Errors": errors
            }

            results.append(record)
            completed += 1

            print(f"Status: {status}")
            print(f"Findings: {len(findings)}")
            print(f"Time: {elapsed_time:.4f} seconds")
            print(f"Progress: {completed}/{total_tests}")

            for finding in findings:
                print(
                    f"  Line {finding.get('line', '?')}: "
                    f"{finding.get('message', '')}"
                )

            # Save after each analysis to preserve progress
            save_results(results)

            # Reduce the chance of hitting API rate limits
            if mode in ("AI", "Hybrid"):
                time.sleep(5)

    print_summary(results)


def save_results(results):

    csv_path = BASE_DIR / "comparative_results.csv"
    json_path = BASE_DIR / "comparative_results.json"

    with open(csv_path, "w", newline="",
              encoding="utf-8") as file:

        writer = csv.DictWriter(
            file,
            fieldnames=list(results[0].keys())
        )

        writer.writeheader()

        for result in results:
            row = result.copy()

            row["Findings"] = json.dumps(row["Findings"])
            row["Errors"] = json.dumps(row["Errors"])

            writer.writerow(row)

    with open(json_path, "w", encoding="utf-8") as file:
        json.dump(results, file, indent=4)


def print_summary(results):

    print("\n" + "=" * 60)
    print("EVALUATION SUMMARY")
    print("=" * 60)

    for mode in analyzers:

        mode_results = [
            result for result in results
            if result["Analysis Mode"] == mode
        ]

        successful = [
            result for result in mode_results
            if result["Status"] == "Completed"
        ]

        partial = [
            result for result in mode_results
            if result["Status"] == "Partial"
        ]

        failed = [
            result for result in mode_results
            if result["Status"] == "Failed"
        ]

        average_time = (
            sum(
                result["Processing Time"]
                for result in successful
            ) / len(successful)
            if successful else 0
        )

        total_findings = sum(
            result["Total Findings"]
            for result in mode_results
        )

        print(f"\n{mode} Analysis")
        print(f"Programs analyzed: {len(mode_results)}")
        print(f"Completed: {len(successful)}")
        print(f"Partial: {len(partial)}")
        print(f"Failed: {len(failed)}")
        print(f"Total findings: {total_findings}")

        if successful:
            print(f"Average completed time: {average_time:.4f}s")
        else:
            print("Average completed time: N/A")

    print("\nResults saved to:")
    print("comparative_results.csv")
    print("comparative_results.json")


if __name__ == "__main__":
    run_evaluation()