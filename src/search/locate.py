import ast


def locate(code_file, name):
    with open(code_file, "r") as file:
        code = file.read()
    tree = ast.parse(code)
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef) and node.name == name:
            return (
                node.lineno,
                node.end_lineno
            )
    raise ValueError