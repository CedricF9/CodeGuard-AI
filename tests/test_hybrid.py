
from unittest.mock import patch
from analyzers.hybrid_analyzer import analyze_hybrid


def test_empty_hybrid_input():
    result = analyze_hybrid("")

    assert result["success"] is False


@patch("analyzers.hybrid_analyzer.analyze_ai")
@patch("analyzers.hybrid_analyzer.analyze_code")
def test_combined_results(mock_static, mock_ai):

    mock_static.return_value = {
        "success": True,
        "findings": [
            {
                "line": 1,
                "type": "error",
                "message": "Undefined variable",
                "symbol": "undefined-variable"
            }
        ],
        "error": None
    }

    mock_ai.return_value = {
        "success": True,
        "findings": [
            {
                "line": 1,
                "type": "Runtime Error",
                "severity": "High",
                "message": "Undefined variable",
                "explanation": "Variable does not exist.",
                "suggestion": "Define the variable."
            }
        ],
        "error": None
    }

    result = analyze_hybrid("print(x)")

    assert result["success"] is True
    assert result["static_count"] == 1
    assert result["ai_count"] == 1
    assert len(result["findings"]) == 2


@patch("analyzers.hybrid_analyzer.analyze_ai")
@patch("analyzers.hybrid_analyzer.analyze_code")
def test_hybrid_api_failure(mock_static, mock_ai):

    mock_static.return_value = {
        "success": True,
        "findings": [],
        "error": None
    }

    mock_ai.return_value = {
        "success": False,
        "findings": [],
        "error": "API unavailable"
    }

    result = analyze_hybrid("print('Hello')")

    assert result["success"] is True
    assert len(result["errors"]) == 1
