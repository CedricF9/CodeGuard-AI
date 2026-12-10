
from analyzers.static_analyzer import analyze_code
from analyzers.ai_analyzer import analyze_ai


def analyze_hybrid(code):

    # Check whether code was submitted
    if not code.strip():
        return {
            "success": False,
            "findings": [],
            "errors": ["No code was provided."]
        }

    # Run both analysis methods
    static_results = analyze_code(code)
    ai_results = analyze_ai(code)

    combined_findings = []
    errors = []

    # Process static analysis results
    if static_results["success"]:

        for issue in static_results["findings"]:

            combined_findings.append({
                "source": "Pylint",
                "line": issue.get("line"),
                "type": issue.get("type", "Unknown"),
                "severity": issue.get("type", "Unknown").upper(),
                "message": issue.get("message", ""),
                "explanation": issue.get("message", ""),
                "suggestion": (
                        "Review Pylint warning: "
                        + issue.get("symbol", "Unknown")
                )
            })

    else:
        errors.append(
            "Static analysis: " + static_results["error"]
        )

    # Process AI analysis results
    if ai_results["success"]:

        for issue in ai_results["findings"]:

            combined_findings.append({
                "source": "AI",
                "line": issue.get("line"),
                "type": issue.get("type", "Unknown"),
                "severity": issue.get("severity", "Unknown"),
                "message": issue.get("message", ""),
                "explanation": issue.get("explanation", ""),
                "suggestion": issue.get("suggestion", "")
            })

    else:
        errors.append(
            "AI analysis: " + ai_results["error"]
        )

    # Return combined results
    return {
        "success": (
                static_results["success"]
                or ai_results["success"]
        ),
        "findings": combined_findings,
        "static_count": len(static_results["findings"]),
        "ai_count": len(ai_results["findings"]),
        "errors": errors
    }
