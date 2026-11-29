
import ast
import operator
import re
import sys

variables = {}

operations = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}


def evaluate(expression):
    tree = ast.parse(expression, mode="eval")

    def run(node):
        if isinstance(node, ast.Expression):
            return run(node.body)

        if isinstance(node, ast.Constant):
            return node.value

        if isinstance(node, ast.Name):
            if node.id in variables:
                return variables[node.id]
            raise NameError(f"Variable '{node.id}' is not defined")

        if isinstance(node, ast.BinOp):
            op = type(node.op)
            if op not in operations:
                raise ValueError("Unsupported operation")
            return operations[op](run(node.left), run(node.right))

        if isinstance(node, ast.UnaryOp):
            value = run(node.operand)
            if isinstance(node.op, ast.USub):
                return -value
            if isinstance(node.op, ast.UAdd):
                return value

        if isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name) and node.func.id == "input":
                prompt = run(node.args[0]) if node.args else ""
                return input(str(prompt))

        raise ValueError("Invalid expression")

    return run(tree)


def execute(source):
    in_block = False

    for line_number, raw_line in enumerate(source.splitlines(), 1):
        line = raw_line.strip()

        if not line or line.startswith("#"):
            continue

        try:
            if line.startswith("by let:"):
                if in_block:
                    raise SyntaxError("Block is already open")

                in_block = True
                line = line[len("by let:"):].strip()

                if line.startswith("«", '"'):
                    line = line[1:].strip()
                else:
                    raise SyntaxError("Expected indent after by let:")

                if line.endswith("»", '"'):
                    line = line[:-1].strip()
                    in_block = False

                if not line:
                    continue

            elif line == "»" or '"':
                if not in_block:
                    raise SyntaxError("Unexpected »")
                in_block = False
                continue

            elif in_block and line.endswith("»", '"'):
                line = line[:-1].strip()
                in_block = False

            if line.startswith("outprint "):
                expression = line[len("outprint "):].strip()
                print(evaluate(expression))
                continue

            if "=" in line:
                name, expression = line.split("=", 1)
                name = name.strip()
                expression = expression.strip()

                if not re.fullmatch(r"[a-zA-Z_][a-zA-Z0-9_]*", name):
                    raise SyntaxError("Invalid variable name")

                variables[name] = evaluate(expression)
                continue

            if line:
                raise SyntaxError("Unknown command")

        except Exception as error:
            print(f"Line {line_number}: {error}")
            return

    if in_block:
        print("Error: variable block was not closed with »")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        with open(sys.argv[1], "r", encoding="utf-8") as file:
            execute(file.read())
    else:
        print("компилятор 0.2")
        print("Enter your A-Noll code. Type EXIT to quit.")

        while True:
            try:
                source = input(">>> ")
                if source.strip().upper() == "EXIT":
                    break
                execute(source)
            except KeyboardInterrupt:
                break
