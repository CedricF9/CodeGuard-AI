
from analyzers.static_analyzer import analyze_code


def test_empty_code():
    result = analyze_code("")

    assert result["success"] is False


def test_valid_code():
    code = '''
"""A simple Python program."""

print("Hello World")
'''

    result = analyze_code(code)

    assert result["success"] is True


def test_undefined_variable():
    code = '''
def calculate():
    return result
'''

    result = analyze_code(code)

    assert result["success"] is True

    assert any(
        issue["symbol"] == "undefined-variable"
        for issue in result["findings"]
    )


def test_syntax_error():
    code = "def calculate("

    result = analyze_code(code)

    assert result["success"] is True

    assert any(
        issue["symbol"] == "syntax-error"
        for issue in result["findings"]
    )
