import json
import pytest
from unittest.mock import patch, MagicMock

from analyzers.ai_analyzer import analyze_ai
from analyzers.static_analyzer import analyze_code
from analyzers.hybrid_analyzer import analyze_hybrid
from database import history
from findings_display import get_severity, get_source
from game_generator import validate_challenges, generate_challenges
from report_generator import generate_pdf


# -------------------------
# Static Analysis Tests
# -------------------------

def test_whitespace_input():
    result = analyze_code("   ")
    assert result["success"] is False


def test_invalid_import():
    result = analyze_code("import nonexistent_module_xyz")
    assert result["success"] is True

    assert any(
        issue.get("symbol") == "import-error"
        for issue in result["findings"]
    )


def test_static_without_api(monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)

    result = analyze_code("print('Hello')")
    assert result["success"] is True


# -------------------------
# AI Response Tests
# -------------------------

@patch("analyzers.ai_analyzer.OpenAI")
def test_invalid_json(mock_openai, monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "test-key")

    response = MagicMock()
    response.choices[0].message.content = "Invalid JSON"

    mock_openai.return_value.chat.completions.create.return_value = response

    result = analyze_ai("print(x)")
    assert result["success"] is False


@patch("analyzers.ai_analyzer.OpenAI")
def test_missing_explanation(mock_openai, monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "test-key")

    response = MagicMock()

    response.choices[0].message.content = json.dumps({
        "findings": [{
            "line": 1,
            "type": "Runtime Error",
            "severity": "High",
            "message": "Undefined variable",
            "suggestion": "Define x."
        }]
    })

    mock_openai.return_value.chat.completions.create.return_value = response

    result = analyze_ai("print(x)")
    assert result["success"] is False


@patch("analyzers.ai_analyzer.OpenAI")
def test_empty_ai_findings(mock_openai, monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "test-key")

    response = MagicMock()
    response.choices[0].message.content = '{"findings": []}'

    mock_openai.return_value.chat.completions.create.return_value = response

    result = analyze_ai("print('Hello')")

    assert result["success"] is True
    assert result["findings"] == []


@patch("analyzers.ai_analyzer.OpenAI")
def test_rate_limit_handling(mock_openai, monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "test-key")

    mock_openai.return_value.chat.completions.create.side_effect = (
        Exception("429 Rate limit exceeded")
    )

    result = analyze_ai("print(x)")
    assert result["success"] is False


# -------------------------
# Hybrid Analysis Tests
# -------------------------

@patch("analyzers.hybrid_analyzer.analyze_ai")
@patch("analyzers.hybrid_analyzer.analyze_code")
def test_both_analyzers_fail(mock_static, mock_ai):

    mock_static.return_value = {
        "success": False,
        "findings": [],
        "error": "Static analysis failed"
    }

    mock_ai.return_value = {
        "success": False,
        "findings": [],
        "error": "AI analysis failed"
    }

    result = analyze_hybrid("print(x)")

    assert result["success"] is False
    assert len(result["errors"]) == 2


@patch("analyzers.hybrid_analyzer.analyze_ai")
@patch("analyzers.hybrid_analyzer.analyze_code")
def test_static_findings_preserved(mock_static, mock_ai):

    mock_static.return_value = {
        "success": True,
        "findings": [{
            "line": 1,
            "type": "error",
            "message": "Undefined variable",
            "symbol": "undefined-variable"
        }],
        "error": None
    }

    mock_ai.return_value = {
        "success": False,
        "findings": [],
        "error": "API unavailable"
    }

    result = analyze_hybrid("print(x)")

    assert result["success"] is True
    assert len(result["findings"]) == 1
    assert result["findings"][0]["source"] == "Pylint"
    assert len(result["errors"]) == 1


# -------------------------
# Database Tests
# -------------------------

def test_database_persistence(tmp_path, monkeypatch):
    monkeypatch.setattr(
        history, "DB_NAME", tmp_path / "test.db"
    )

    history.initialize_database()

    history.save_analysis(
        "print('Hello')",
        "Static Analysis",
        {
            "success": True,
            "findings": [],
            "error": None
        }
    )

    history.initialize_database()

    records = history.get_history()

    assert len(records) == 1
    assert records[0]["source_code"] == "print('Hello')"


def test_code_with_quotes(tmp_path, monkeypatch):
    monkeypatch.setattr(
        history, "DB_NAME", tmp_path / "test.db"
    )

    history.initialize_database()

    code = """print("It's working")"""

    history.save_analysis(
        code,
        "Static Analysis",
        {
            "success": True,
            "findings": [],
            "error": None
        }
    )

    records = history.get_history()
    assert records[0]["source_code"] == code


def test_empty_history(tmp_path, monkeypatch):
    monkeypatch.setattr(
        history, "DB_NAME", tmp_path / "test.db"
    )

    history.initialize_database()
    assert history.get_history() == []


# -------------------------
# Findings Display Tests
# -------------------------

@pytest.mark.parametrize("issue, expected", [
    ({"severity": "High"}, "High"),
    ({"type": "error"}, "High"),
    ({"type": "warning"}, "Medium"),
    ({"type": "convention"}, "Low"),
    ({"type": "refactor"}, "Low"),
    ({}, "Unknown")
])
def test_severity_classification(issue, expected):
    assert get_severity(issue) == expected


def test_pylint_source():
    issue = {"symbol": "undefined-variable"}
    assert get_source(issue) == "Pylint"


def test_ai_source():
    issue = {"explanation": "Logic error"}
    assert get_source(issue) == "AI"


# -------------------------
# PDF Report Tests
# -------------------------

def test_pdf_generation():
    results = {
        "success": True,
        "findings": [{
            "line": 1,
            "type": "Runtime Error",
            "severity": "High",
            "message": "Division by zero",
            "explanation": "Cannot divide by zero.",
            "suggestion": "Check the denominator."
        }],
        "error": None,
        "execution_time": 1.0
    }

    pdf = generate_pdf("AI Analysis", results)

    assert isinstance(pdf, bytes)
    assert pdf.startswith(b"%PDF")
    assert len(pdf) > 100


def test_empty_pdf_report():
    results = {
        "success": True,
        "findings": [],
        "error": None,
        "execution_time": 0.5
    }

    pdf = generate_pdf("Static Analysis", results)

    assert pdf.startswith(b"%PDF")


# -------------------------
# Bug Hunter Tests
# -------------------------

def create_test_challenge():
    return {
        "title": "Mission One",
        "difficulty": "Easy",
        "code": "print(x)",
        "options": [
            "Undefined variable",
            "Syntax error",
            "Invalid index",
            "No bug"
        ],
        "answer": 0,
        "hint": "Check the variable.",
        "explanation": "The variable is undefined.",
        "fix": "x = 5\nprint(x)",
        "bug_free": False
    }


def test_valid_challenge():
    challenge = create_test_challenge()

    result = validate_challenges(
        [challenge], 1, "Easy", False
    )

    assert len(result) == 1
    assert result[0]["xp"] == 100

    correct_answer = result[0]["options"][
        result[0]["answer"]
    ]

    assert correct_answer == "Undefined variable"


def test_invalid_answer_index():
    challenge = create_test_challenge()
    challenge["answer"] = 5

    with pytest.raises(ValueError):
        validate_challenges(
            [challenge], 1, "Easy", False
        )


def test_incorrect_challenge_count():
    challenge = create_test_challenge()

    with pytest.raises(ValueError):
        validate_challenges(
            [challenge], 5, "Easy", False
        )


def test_missing_challenge_hint():
    challenge = create_test_challenge()
    del challenge["hint"]

    with pytest.raises(ValueError):
        validate_challenges(
            [challenge], 1, "Easy", False
        )


def test_invalid_suggested_fix():
    challenge = create_test_challenge()
    challenge["fix"] = "def broken("

    with pytest.raises(SyntaxError):
        validate_challenges(
            [challenge], 1, "Easy", False
        )


def test_duplicate_answer_choices():
    challenge = create_test_challenge()
    challenge["options"] = ["A", "A", "B", "C"]

    with pytest.raises(ValueError):
        validate_challenges(
            [challenge], 1, "Easy", False
        )


@patch("game_generator.OpenAI")
def test_game_api_failure(mock_openai, monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "test-key")

    mock_openai.return_value.chat.completions.create.side_effect = (
        Exception("API unavailable")
    )

    result = generate_challenges(
        count=5,
        difficulty="Easy"
    )

    assert result["success"] is False
    assert result["challenges"] == []