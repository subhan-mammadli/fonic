"""Tests for Fonic's core functions and command-line orchestration.

Every test is offline: the AI client is replaced with a fake, so no API key
or network connection is needed to run the suite.
"""

from __future__ import annotations

import os

import openai
import pytest
from dotenv import dotenv_values

import project
from project import (
    FonicError,
    Function,
    extract_function,
    find_function,
    generate_name,
    get_api_key,
    list_functions,
    load_prompt,
    main,
    normalize_name,
    parse_args,
    read_source,
    save_token,
)

SAMPLE_SOURCE = """\
import os


def first(value):
    return value + 1


def second(value):
    return value * 2
"""

DECORATED_SOURCE = """\
def decorator(function):
    return function


@decorator
def target():
    return 1
"""


def test_parse_args():
    args = parse_args(["example.py", "process"])
    assert args.file == "example.py"
    assert args.name == "process"
    assert args.list is False

    args = parse_args(["--list", "example.py"])
    assert args.list is True
    assert args.file == "example.py"
    assert args.name is None

    args = parse_args(["--init", "secret"])
    assert args.init == "secret"


def test_parse_args_rejects_missing_arguments():
    with pytest.raises(SystemExit):
        parse_args([])
    with pytest.raises(SystemExit):
        parse_args(["example.py"])
    with pytest.raises(SystemExit):
        parse_args(["--list"])


def test_parse_args_rejects_conflicting_init():
    with pytest.raises(SystemExit):
        parse_args(["--init", "secret", "example.py"])
    with pytest.raises(SystemExit):
        parse_args(["--init", "secret", "--list", "example.py"])


def test_read_source(tmp_path):
    path = tmp_path / "sample.py"
    path.write_text("print('hello')\n", encoding="utf-8")

    assert read_source(path) == "print('hello')\n"
    with pytest.raises(FonicError, match="could not read"):
        read_source(tmp_path / "missing.py")


def test_list_functions():
    functions = list_functions(SAMPLE_SOURCE)

    assert [function.name for function in functions] == ["first", "second"]
    assert functions[0] == Function("first", 4, 5)
    assert functions[1] == Function("second", 8, 9)


def test_list_functions_includes_decorators():
    target = find_function(DECORATED_SOURCE, "target")

    assert target == Function("target", 5, 7)


def test_find_function():
    function = find_function(SAMPLE_SOURCE, "second")
    assert function == Function("second", 8, 9)

    with pytest.raises(FonicError, match="not found"):
        find_function(SAMPLE_SOURCE, "missing")

    with pytest.raises(FonicError, match="parse"):
        find_function("def broken(:\n", "broken")


def test_extract_function():
    function = find_function(SAMPLE_SOURCE, "first")

    assert extract_function(SAMPLE_SOURCE, function) == (
        "def first(value):\n    return value + 1\n"
    )


def test_load_prompt(tmp_path):
    path = tmp_path / "prompt.txt"
    path.write_text("Return one word.\n", encoding="utf-8")

    assert load_prompt(path) == "Return one word."

    with pytest.raises(FonicError, match="could not read"):
        load_prompt(tmp_path / "missing.txt")

    path.write_text("   \n", encoding="utf-8")
    with pytest.raises(FonicError, match="empty"):
        load_prompt(path)


def test_save_token(tmp_path):
    path = tmp_path / ".env"
    save_token("  secret-key  ", path)

    assert dotenv_values(path)["FONIC_API_KEY"] == "secret-key"
    if os.name == "posix":
        assert path.stat().st_mode & 0o777 == 0o600

    with pytest.raises(FonicError, match="cannot be empty"):
        save_token("   ", path)


def test_normalize_name():
    assert normalize_name("slugify") == "slugify"
    assert normalize_name("`parse_date`\n") == "parse_date"
    assert normalize_name("```python\nslugify\n```") == "slugify"

    with pytest.raises(FonicError, match="empty"):
        normalize_name("   ")

    with pytest.raises(FonicError, match="invalid Python name"):
        normalize_name("Slugify")

    with pytest.raises(FonicError, match="invalid Python name"):
        normalize_name("parse date")

    with pytest.raises(FonicError, match="keyword"):
        normalize_name("class")


class FakeNamer:
    """Stand-in for src.ai.Namer that never touches the network."""

    def __init__(self, api_key, model, base_url):
        self.api_key = api_key
        self.model = model
        self.base_url = base_url

    def name(self, prompt, code):
        return "`slugify`"


def test_generate_name(monkeypatch):
    monkeypatch.setattr(project, "Namer", FakeNamer)

    result = generate_name(
        "test-key",
        "system prompt",
        "def process(data): ...",
        "test-model",
        "https://example.test/v1",
    )

    assert result == "slugify"


def test_generate_name_rejects_invalid_output(monkeypatch):
    class BadNamer(FakeNamer):
        def name(self, prompt, code):
            return "not a name"

    monkeypatch.setattr(project, "Namer", BadNamer)

    with pytest.raises(FonicError, match="invalid Python name"):
        generate_name("test-key", "system prompt", "def process(data): ...")


def test_generate_name_wraps_api_errors(monkeypatch):
    class ErrorNamer(FakeNamer):
        def name(self, prompt, code):
            raise openai.OpenAIError("boom")

    monkeypatch.setattr(project, "Namer", ErrorNamer)

    with pytest.raises(FonicError, match="AI request failed"):
        generate_name("test-key", "system prompt", "def process(data): ...")


def test_get_api_key(monkeypatch):
    monkeypatch.setattr(project, "load_dotenv", lambda *args, **kwargs: None)
    monkeypatch.delenv("FONIC_API_KEY", raising=False)
    monkeypatch.delenv("GROQ_API_KEY", raising=False)

    with pytest.raises(FonicError, match="not set"):
        get_api_key()

    monkeypatch.setenv("FONIC_API_KEY", "secret")
    assert get_api_key() == "secret"

    monkeypatch.delenv("FONIC_API_KEY")
    monkeypatch.setenv("GROQ_API_KEY", "fallback")
    assert get_api_key() == "fallback"


def test_main_lists_functions(tmp_path, capsys):
    path = tmp_path / "sample.py"
    path.write_text(SAMPLE_SOURCE, encoding="utf-8")

    assert main(["--list", str(path)]) == 0

    output = capsys.readouterr().out
    assert "first" in output
    assert "second" in output


def test_main_reports_missing_file(capsys):
    assert main(["missing.py", "main"]) == 1
    assert "could not read" in capsys.readouterr().err


def test_main_saves_token(monkeypatch, capsys):
    saved = {}

    def fake_save_token(token):
        saved["token"] = token

    monkeypatch.setattr(project, "save_token", fake_save_token)

    assert main(["--init", "secret-key"]) == 0
    assert saved["token"] == "secret-key"
    assert "API key saved" in capsys.readouterr().out


def test_main_generates_name(tmp_path, monkeypatch, capsys):
    path = tmp_path / "sample.py"
    path.write_text(SAMPLE_SOURCE, encoding="utf-8")

    monkeypatch.setenv("FONIC_API_KEY", "test-key")
    monkeypatch.setattr(project, "load_dotenv", lambda *args, **kwargs: None)
    monkeypatch.setattr(
        project,
        "generate_name",
        lambda *args, **kwargs: "increment",
    )

    assert main([str(path), "first"]) == 0
    assert capsys.readouterr().out.strip() == "increment"
