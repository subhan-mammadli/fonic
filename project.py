"""Fonic: suggest a clear name for a Python function.

This file contains the command-line interface and the core, testable
functions required by the CS50P final project specification.
"""

from __future__ import annotations

import argparse
import ast
import keyword
import os
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Sequence

import openai
from dotenv import load_dotenv, set_key

from src.ai import DEFAULT_BASE_URL, DEFAULT_MODEL, Namer

__version__ = "1.0.0"

PROJECT_ROOT = Path(__file__).resolve().parent
ENV_PATH = PROJECT_ROOT / ".env"
PROMPT_PATH = PROJECT_ROOT / "prompt.txt"

API_KEY_ENV = "FONIC_API_KEY"
FALLBACK_API_KEY_ENV = "GROQ_API_KEY"
NAME_PATTERN = re.compile(r"[a-z_][a-z0-9_]*")


class FonicError(Exception):
    """An error that should be shown to the user without a traceback."""


@dataclass(frozen=True)
class Function:
    """The name and line span of a function definition."""

    name: str
    start: int
    end: int


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    """Parse command-line arguments and validate their combinations."""
    parser = argparse.ArgumentParser(
        prog="fonic",
        description="Suggest a clear name for a Python function using an LLM.",
    )
    parser.add_argument(
        "file",
        nargs="?",
        help="Python file that contains the function",
    )
    parser.add_argument(
        "name",
        nargs="?",
        help="name of the function to rename",
    )
    parser.add_argument(
        "--init",
        metavar="API_KEY",
        help="save an API key to .env and exit",
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="list the functions in FILE and exit",
    )
    parser.add_argument(
        "--model",
        metavar="MODEL",
        help=f"model to use (default: {DEFAULT_MODEL})",
    )
    parser.add_argument(
        "--base-url",
        metavar="URL",
        help=f"OpenAI-compatible API base URL (default: {DEFAULT_BASE_URL})",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )

    args = parser.parse_args(argv)

    if args.init:
        if args.file or args.name or args.list:
            parser.error("--init cannot be combined with FILE, FUNCTION_NAME, or --list")
        return args

    if args.list:
        if not args.file or args.name:
            parser.error("--list requires exactly one FILE argument")
        return args

    if not args.file or not args.name:
        parser.error("the following arguments are required: FILE FUNCTION_NAME")

    return args


def read_source(path: str | Path) -> str:
    """Read a Python source file as UTF-8 text."""
    try:
        return Path(path).read_text(encoding="utf-8")
    except UnicodeDecodeError as exc:
        raise FonicError(f"{path} is not valid UTF-8 text.") from exc
    except OSError as exc:
        detail = exc.strerror or str(exc)
        raise FonicError(f"could not read {path}: {detail}") from exc


def list_functions(source: str) -> list[Function]:
    """Return every function definition found in *source*, in source order."""
    try:
        tree = ast.parse(source)
    except SyntaxError as exc:
        where = f" on line {exc.lineno}" if exc.lineno else ""
        raise FonicError(
            f"could not parse Python source{where}: {exc.msg}"
        ) from exc

    functions = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            start = min(
                [node.lineno, *(decorator.lineno for decorator in node.decorator_list)]
            )
            end = node.end_lineno or node.lineno
            functions.append(Function(node.name, start, end))

    return sorted(functions, key=lambda function: (function.start, function.name))


def find_function(source: str, name: str) -> Function:
    """Find one function by name, or raise a helpful FonicError."""
    functions = list_functions(source)
    for function in functions:
        if function.name == name:
            return function

    available = ", ".join(function.name for function in functions) or "none"
    raise FonicError(
        f"function '{name}' was not found. Available functions: {available}."
    )


def extract_function(source: str, function: Function) -> str:
    """Return the exact source lines occupied by *function*."""
    lines = source.splitlines(keepends=True)
    return "".join(lines[function.start - 1 : function.end])


def load_prompt(path: Path = PROMPT_PATH) -> str:
    """Load the system prompt that is sent to the model."""
    try:
        prompt = path.read_text(encoding="utf-8").strip()
    except UnicodeDecodeError as exc:
        raise FonicError(f"prompt file {path} is not valid UTF-8 text.") from exc
    except OSError as exc:
        detail = exc.strerror or str(exc)
        raise FonicError(f"could not read prompt file {path}: {detail}") from exc

    if not prompt:
        raise FonicError(f"prompt file {path} is empty.")

    return prompt


def save_token(token: str, path: Path = ENV_PATH) -> None:
    """Save an API key in a .env file and restrict its permissions."""
    token = token.strip()
    if not token:
        raise FonicError("the API key cannot be empty.")

    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        set_key(str(path), API_KEY_ENV, token)
    except OSError as exc:
        detail = exc.strerror or str(exc)
        raise FonicError(f"could not save the API key to {path}: {detail}") from exc

    try:
        path.chmod(0o600)
    except OSError:
        # chmod is not available on every platform; the key is still saved.
        pass


def get_api_key() -> str:
    """Return the API key from the environment or the project's .env file."""
    load_dotenv(ENV_PATH)

    for variable in (API_KEY_ENV, FALLBACK_API_KEY_ENV):
        token = os.getenv(variable, "").strip()
        if token:
            return token

    raise FonicError(
        f"{API_KEY_ENV} is not set. Get a free key at "
        "https://console.groq.com/keys and run: "
        "python project.py --init YOUR_KEY"
    )


def normalize_name(raw: str) -> str:
    """Validate and clean the model's answer, which must be one Python name."""
    text = raw.strip()

    # Models sometimes wrap a single name in a Markdown code fence.
    if text.startswith("```"):
        lines = text.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        text = "\n".join(lines)

    candidates = []
    for line in text.splitlines():
        candidate = line.strip().strip("`'\".,:; ")
        if candidate:
            candidates.append(candidate)

    if not candidates:
        raise FonicError("the model returned an empty name.")

    name = candidates[0]
    if not NAME_PATTERN.fullmatch(name):
        raise FonicError(
            f"the model returned an invalid Python name: {raw.strip()!r}. "
            "Expected a single snake_case word."
        )

    if keyword.iskeyword(name):
        raise FonicError(f"the model returned a Python keyword: {name!r}.")

    return name


def generate_name(
    api_key: str,
    prompt: str,
    code: str,
    model: str = DEFAULT_MODEL,
    base_url: str = DEFAULT_BASE_URL,
) -> str:
    """Send *code* to the model and return a validated function name."""
    try:
        namer = Namer(api_key, model, base_url)
        raw = namer.name(prompt, code)
    except openai.AuthenticationError as exc:
        raise FonicError(
            "the API key was rejected. Check it and run: "
            "python project.py --init YOUR_KEY"
        ) from exc
    except openai.OpenAIError as exc:
        raise FonicError(f"the AI request failed: {exc}") from exc

    return normalize_name(raw)


def main(argv: Sequence[str] | None = None) -> int:
    """Run the command-line interface. Return 0 on success, 1 on error."""
    args = parse_args(argv)

    try:
        if args.init:
            save_token(args.init)
            print(f"API key saved to {ENV_PATH}")
            return 0

        source = read_source(args.file)

        if args.list:
            functions = list_functions(source)
            if not functions:
                print("No functions found.")
                return 0
            for function in functions:
                print(f"{function.start:>4}  {function.name}")
            return 0

        function = find_function(source, args.name)
        code = extract_function(source, function)
        prompt = load_prompt()
        api_key = get_api_key()
        model = args.model or os.getenv("FONIC_MODEL") or DEFAULT_MODEL
        base_url = args.base_url or os.getenv("FONIC_BASE_URL") or DEFAULT_BASE_URL
        print(generate_name(api_key, prompt, code, model, base_url))
        return 0

    except FonicError as exc:
        print(f"fonic: error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
