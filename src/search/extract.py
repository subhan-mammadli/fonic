def extract(file: str, start: int, end: int):
    lines = file.splitlines(True)
    return lines[start - 1 : end]
