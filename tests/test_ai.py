
from unittest.mock import patch, MagicMock
from analyzers.ai_analyzer import analyze_ai


def test_empty_ai_input():
    result = analyze_ai("")

    assert result["success"] is False


def test_missing_api_key(monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)

    result = analyze_ai("print('Hello')")

    assert result["success"] is False
    assert "API key" in result["error"]


@patch("analyzers.ai_analyzer.OpenAI")
def test_ai_response(mock_openai, monkeypatch):

    monkeypatch.setenv("GROQ_API_KEY", "test-key")

    mock_response = MagicMock()

    mock_response.choices[0].message.content = '''
    {
        "findings": [
            {
                "line": 1,
                "type": "Runtime Error",
                "severity": "High",
                "message": "Division by zero",
                "explanation": "Cannot divide by zero.",
                "suggestion": "Check the denominator."
            }
        ]
    }
    '''

    mock_openai.return_value.chat.completions.create.return_value = (
        mock_response
    )

    result = analyze_ai("print(10 / 0)")

    assert result["success"] is True
    assert len(result["findings"]) == 1


@patch("analyzers.ai_analyzer.OpenAI")
def test_api_failure(mock_openai, monkeypatch):

    monkeypatch.setenv("GROQ_API_KEY", "test-key")

    mock_openai.return_value.chat.completions.create.side_effect = (
        Exception("API unavailable")
    )

    result = analyze_ai("print('Hello')")

    assert result["success"] is False
