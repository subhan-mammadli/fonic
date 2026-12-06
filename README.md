# Fonic

#### Video Demo: https://youtu.be/-BzwLF-A3xE

[![CS50P Certificate](https://img.shields.io/badge/CS50P-Certificate-brightgreen)](https://cs50.harvard.edu/certificates/579af940-6f19-499c-ac61-84d2d53c831a)

#### Description:

Fonic is a command-line Python program that suggests a clear, descriptive name
for a Python function. Naming things is one of the most repetitive parts of
programming: a function called `process`, `handle`, or `do_stuff` forces every
future reader to open the file and reverse-engineer its purpose. Fonic reads a
single function from a Python file, sends its source code to a large language
model, and prints one short `snake_case` name that describes what the function
does.

The tool is deliberately small and safe. It does not rewrite the file or change
the function signature. It only prints a suggestion, so the programmer stays in
control and can review the name before using it.

## Demo

```console
$ python project.py --list samples/example.py
   6  process
  13  total
  18  main

$ python project.py samples/example.py process
slugify
```

In this example, `process` is a vague name. Fonic reads the function body,
recognizes that it lowercases text and replaces non-alphanumeric characters with
hyphens, and suggests `slugify`.

## How it works

Fonic follows a short pipeline:

1. `parse_args` validates the command-line arguments.
2. `read_source` reads the Python file as UTF-8 text.
3. `list_functions` parses the file with Python's `ast` module and records the
   name, start line, and end line of every function. `find_function` selects the
   requested one.
4. `extract_function` returns the exact source lines of that function, including
   its decorators.
5. `load_prompt` reads the system prompt from `prompt.txt`, and `get_api_key`
   loads the API key from the environment or from `.env`.
6. `generate_name` sends the prompt and the extracted function to an
   OpenAI-compatible chat model. The answer is cleaned and validated by
   `normalize_name`, which requires a single lowercase `snake_case` identifier
   and rejects Python keywords.
7. `main` prints the name. All expected failures are converted to a
   `FonicError` and printed as a short message instead of a traceback.

### Why AST instead of regular expressions?

A regular expression that looks for `def name(` would fail on decorators,
nested functions, strings containing the word `def`, comments, and multiline
signatures. Python's built-in `ast` module understands the language, so it gives
the real start and end lines of a function. This is both shorter and more
reliable than a hand-written parser.

### Why only one word?

The project intentionally solves one narrow problem well. Restricting the answer
to one identifier means Fonic does not have to guess new parameter names or
rewrite call sites. It also makes the output easy to pipe into other tools.

## Files

- `project.py` — the command-line interface and the required top-level
  functions: `main`, `parse_args`, `read_source`, `list_functions`,
  `find_function`, `extract_function`, `load_prompt`, `save_token`,
  `get_api_key`, `normalize_name`, and `generate_name`.
- `test_project.py` — the `pytest` suite. It covers argument parsing, AST
  location, extraction, prompt loading, token storage, name validation, API
  error handling, and four end-to-end CLI paths.
- `src/ai.py` — the `Namer` class, a thin wrapper around the OpenAI Python SDK
  and the OpenAI-compatible chat-completions endpoint.
- `prompt.txt` — the system prompt sent to the model.
- `samples/example.py` — a small, runnable sample used in the demo and in the
  command-line tests.
- `requirements.txt` — the pip dependencies.
- `.env.example` — a template for local configuration.
- `SUBMISSION_CHECKLIST.md` — a checklist for the CS50P submission.
- `VIDEO_SCRIPT.md` — a timed script for the required video demo.

## Installation

```console
$ git clone https://github.com/subhan-mammadli/fonic.git
$ cd fonic
$ python3 -m venv .venv
$ source .venv/bin/activate
$ pip install -r requirements.txt
```

On Windows, activate the environment with `.venv\Scripts\activate`.

## API key

Fonic uses Groq's free OpenAI-compatible API by default. Groq is fast, does not
require a credit card for its free tier, and works with the official `openai`
Python package. The original version of this project used GitHub Models, but
that service was retired on 30 July 2026, so the API layer was migrated.

1. Create a free key at <https://console.groq.com/keys>.
2. Save it locally:

```console
$ python project.py --init YOUR_GROQ_KEY
```

The key is written to `.env`, which is ignored by Git and restricted to the
current user with `chmod 600`. You can also provide it through an environment
variable:

```console
$ export FONIC_API_KEY=YOUR_GROQ_KEY
```

Never commit `.env`. The repository contains only `.env.example`.

## Usage

```console
$ python project.py FILE FUNCTION_NAME
$ python project.py --list FILE
$ python project.py --version
```

Examples:

```console
$ python project.py samples/example.py process
slugify

$ python project.py samples/example.py total
sum_values

$ python project.py --list samples/example.py
   6  process
  13  total
  18  main
```

The prompt file and `.env` file are resolved relative to `project.py`, so the
program can be started from any working directory. The `FILE` argument is
resolved relative to the current directory, as usual.

Any OpenAI-compatible provider can be used through `--base-url` and `--model`,
or through the `FONIC_BASE_URL` and `FONIC_MODEL` environment variables:

```console
$ python project.py --base-url https://api.openai.com/v1 \
    --model gpt-4o-mini samples/example.py process
```

Other OpenAI-compatible providers such as OpenRouter, Google Gemini, and OpenAI
work the same way. If Groq changes its model catalog, choose a current model
from <https://console.groq.com/docs/models> and pass it with `--model`.

Expected failures are reported clearly:

```console
$ python project.py samples/example.py missing
fonic: error: function 'missing' was not found. Available functions: process, total, main.

$ python project.py samples/example.py process
fonic: error: FONIC_API_KEY is not set. Get a free key at https://console.groq.com/keys and run: python project.py --init YOUR_KEY
```

## Tests

```console
$ python -m pytest -q
```

The suite is fully offline: the `Namer` class is replaced with fakes, so no API
key and no network connection are required. The tests use `tmp_path` for file
operations and `monkeypatch` for environment variables. The suite is fast enough
to run before every commit.

## Design decisions

The project separates pure logic from input/output. Functions such as
`list_functions`, `find_function`, `extract_function`, and `normalize_name`
take strings and return data, which makes them easy to test without touching the
filesystem or the network. `main` is the only function that prints, reads the
environment, and decides the process exit code.

A `Function` dataclass keeps the name and line span together instead of passing
loosely related integers around. A custom `FonicError` distinguishes expected
user errors from programming errors: expected errors become a one-line message
and exit code 1, while unexpected bugs still produce a traceback that is useful
for debugging.

The `Namer` class is intentionally small. It owns only the HTTP client and the
chat request; prompt construction, output validation, and error presentation
belong to `project.py`. This keeps the external dependency isolated and makes
the rest of the program testable.

Finally, Fonic suggests names but never edits source code. Automatically
rewriting a file would require handling call sites, scopes, imports, and name
collisions. That is a much larger problem, and doing it half-correctly would be
worse than doing nothing.

## Limitations and future work

- The model can suggest a name that is grammatically valid but semantically
  weak. Fonic validates the format, not the quality, so the user should review
  the suggestion.
- Fonic needs an internet connection and an API key. The free Groq tier has rate
  limits.
- The tool sends the selected function's source code to the API. Users should
  not run it on code they are not allowed to share.
- Fonic currently reports the first function with a matching name when a file
  contains duplicates.
- Possible extensions include an `--apply` flag with a backup, a local cache for
  repeated requests, batch mode for several functions, and a configuration file.

## CS50P concepts used

The project uses functions, conditionals, loops, exceptions, file I/O, regular
expressions, object-oriented programming, third-party libraries, command-line
arguments, unit tests, and a clean project layout. It also required reading
the documentation of `argparse`, `ast`, `pathlib`, `openai`, `python-dotenv`,
and `pytest`.

## Certificate

Fonic was completed as the final project for CS50's Introduction to
Programming with Python. The certificate was awarded in 2026.

- [Verify the CS50P certificate](https://cs50.harvard.edu/certificates/579af940-6f19-499c-ac61-84d2d53c831a)
- [PDF copy of the certificate](CS50P.pdf)

## Acknowledgements

Thanks to the CS50P staff for the course and to Groq for a free API tier that
makes a live demo possible without billing. The OpenAI Python SDK is used under
its own license.

This project was created as the final project for CS50's Introduction to
Programming with Python.
