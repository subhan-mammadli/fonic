# Fonic — Video Demo Script (maximum 3 minutes)

Record the terminal at a readable font size. Do not show your API key or the
contents of `.env` on screen.

## 0:00–0:20 — Required opening

Show a title slide (or a terminal banner) with:

```text
Project:  Fonic
Name:     Subhan Mammadli
GitHub:   subhan-mammadli
edX:      <your edX username>
Location: <your city>, <your country>
Date:     <date>
```

Say: "Hi, I'm Subhan Mammadli. This is Fonic, my CS50P final project."

## 0:20–0:45 — The problem

Say: "Naming functions is repetitive and easy to get wrong. Names like
`process` or `do_stuff` force the next reader to open the file. Fonic reads one
function and suggests a short, descriptive name."

Show the vague function in `samples/example.py`:

```console
$ sed -n '6,10p' samples/example.py
```

## 0:45–1:20 — List functions and run Fonic

```console
$ python project.py --list samples/example.py
   6  process
  13  total
  18  main

$ python project.py samples/example.py process
slugify
```

Say: "Fonic found the function with Python's AST module, extracted exactly those
lines, sent them to the model, and validated that the answer is one snake_case
word. It only prints a suggestion; it never edits my file."

## 1:20–1:50 — Error handling

Show a missing function and a missing key:

```console
$ python project.py samples/example.py missing
fonic: error: function 'missing' was not found. Available functions: process, total, main.
```

Say: "Expected errors are short messages with exit code 1. Unexpected bugs
still produce a traceback, which is useful while debugging."

## 1:50–2:25 — Tests

```console
$ python -m pytest -q
```

Say: "The test suite is offline. The AI client is replaced with fakes, so tests
do not need a key or a network connection. The tests cover argument parsing,
AST location, extraction, prompt loading, token storage, name validation, API
errors, and four end-to-end CLI paths."

Optionally show the structure:

```console
$ ls -1
$ sed -n '1,40p' project.py
```

## 2:25–2:50 — Design choices

Say: "I used AST instead of regular expressions because regex breaks on
decorators, nested functions, strings, and comments. I kept the AI client in a
small `Namer` class and put the pure logic in `project.py`, so most functions
are easy to test. The output is validated with a regular expression and rejected
if it is a Python keyword."

## 2:50–3:00 — Close

Say: "Fonic is written in Python and uses `argparse`, `ast`, `pathlib`,
`openai`, `python-dotenv`, and `pytest`. Thank you for watching."

Stop recording before 3:00.
