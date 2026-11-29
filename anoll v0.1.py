
import sys

variables = {}

def run(filename):
    with open(filename, "r", encoding="utf-8") as file:
        lines = file.readlines()

    for line_number, line in enumerate(lines, 1):
        line = line.strip()

        if not line:
            continue

        if line.startswith("let "):
            name, value = line[4:].split("=", 1)
            name = name.strip()
            value = value.strip()

            try:
                variables[name] = eval(value, {"__builtins__": {}}, variables)
            except Exception:
                print(f"Error on line {line_number}")
                return

        elif line.startswith("print "):
            value = line[6:].strip()
            try:
                print(eval(value, {"__builtins__": {}}, variables))
            except Exception:
                print(f"Error on line {line_number}")
                return

        else:
            print(f"Unknown command on line {line_number}")
            return

if len(sys.argv) > 1:
    run(sys.argv[1])
else:
    print("interpreter")
    print("coded by neverthelessov")
