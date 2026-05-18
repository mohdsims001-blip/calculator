import ast
import math
import operator as op
import tkinter as tk
from tkinter import ttk

_ALLOWED_OPERATORS = {
    ast.Add: op.add,
    ast.Sub: op.sub,
    ast.Mult: op.mul,
    ast.Div: op.truediv,
    ast.FloorDiv: op.floordiv,
    ast.Mod: op.mod,
    ast.Pow: op.pow,
    ast.USub: op.neg,
    ast.UAdd: op.pos,
}

_ALLOWED_NAMES = {
    "pi": math.pi,
    "e": math.e,
    "tau": math.tau,
    "abs": abs,
    "round": round,
    "pow": pow,
    "sqrt": math.sqrt,
    "sin": math.sin,
    "cos": math.cos,
    "tan": math.tan,
}


def evaluate(expression: str) -> float:
    expression = expression.strip()
    if not expression:
        raise ValueError("Empty expression")
    parsed = ast.parse(expression, mode="eval")
    return _eval_node(parsed.body)


def _eval_node(node):
    if isinstance(node, ast.Constant):
        if isinstance(node.value, (int, float)):
            return node.value
        raise ValueError(f"Unsupported constant: {node.value!r}")

    if isinstance(node, ast.BinOp):
        operator = _ALLOWED_OPERATORS.get(type(node.op))
        if operator is None:
            raise ValueError(f"Unsupported operator: {type(node.op).__name__}")
        return operator(_eval_node(node.left), _eval_node(node.right))

    if isinstance(node, ast.UnaryOp):
        operator = _ALLOWED_OPERATORS.get(type(node.op))
        if operator is None:
            raise ValueError(f"Unsupported unary operator: {type(node.op).__name__}")
        return operator(_eval_node(node.operand))

    if isinstance(node, ast.Name):
        if node.id in _ALLOWED_NAMES:
            return _ALLOWED_NAMES[node.id]
        raise ValueError(f"Unknown name: {node.id}")

    if isinstance(node, ast.Call):
        if not isinstance(node.func, ast.Name):
            raise ValueError("Only simple function calls are allowed")
        function = _ALLOWED_NAMES.get(node.func.id)
        if function is None or not callable(function):
            raise ValueError(f"Unsupported function: {node.func.id}")
        return function(*[_eval_node(arg) for arg in node.args])

    raise ValueError(f"Unsupported expression: {type(node).__name__}")


def create_calculator():
    root = tk.Tk()
    root.title("Calculator")
    root.resizable(False, False)

    style = ttk.Style(root)
    style.configure("Calculator.TButton", font=("Segoe UI", 12), padding=8)
    style.configure("Calculator.TEntry", font=("Segoe UI", 18))

    expression_var = tk.StringVar()

    entry = ttk.Entry(root, textvariable=expression_var, justify="right", style="Calculator.TEntry")
    entry.grid(row=0, column=0, columnspan=4, sticky="nsew", padx=10, pady=(10, 4))
    entry.focus()

    def insert_token(token: str) -> None:
        current = expression_var.get()
        expression_var.set(current + token)

    def clear_expression() -> None:
        expression_var.set("")

    def calculate_result() -> None:
        try:
            result = evaluate(expression_var.get())
            expression_var.set(str(result))
        except Exception as exc:
            expression_var.set(f"Error: {exc}")

    buttons = [
        ("7", lambda: insert_token("7")),
        ("8", lambda: insert_token("8")),
        ("9", lambda: insert_token("9")),
        ("/", lambda: insert_token("/")),
        ("4", lambda: insert_token("4")),
        ("5", lambda: insert_token("5")),
        ("6", lambda: insert_token("6")),
        ("*", lambda: insert_token("*")),
        ("1", lambda: insert_token("1")),
        ("2", lambda: insert_token("2")),
        ("3", lambda: insert_token("3")),
        ("-", lambda: insert_token("-")),
        ("0", lambda: insert_token("0")),
        (".", lambda: insert_token(".")),
        ("(", lambda: insert_token("(")),
        (")", lambda: insert_token(")")),
        ("pi", lambda: insert_token("pi")),
        ("e", lambda: insert_token("e")),
        ("sqrt", lambda: insert_token("sqrt(")),
        ("+", lambda: insert_token("+")),
        ("sin", lambda: insert_token("sin(")),
        ("cos", lambda: insert_token("cos(")),
        ("tan", lambda: insert_token("tan(")),
        ("^", lambda: insert_token("**")),
        ("C", clear_expression),
        ("=", calculate_result),
    ]

    row = 1
    col = 0
    for label, action in buttons:
        button = ttk.Button(root, text=label, command=action, style="Calculator.TButton")
        button.grid(row=row, column=col, sticky="nsew", padx=4, pady=4)
        col += 1
        if col >= 4:
            col = 0
            row += 1

    equal_button = ttk.Button(root, text="=", command=calculate_result, style="Calculator.TButton")
    equal_button.grid(row=row, column=0, columnspan=2, sticky="nsew", padx=4, pady=4)

    clear_button = ttk.Button(root, text="C", command=clear_expression, style="Calculator.TButton")
    clear_button.grid(row=row, column=2, columnspan=2, sticky="nsew", padx=4, pady=4)

    for index in range(4):
        root.grid_columnconfigure(index, weight=1)
    for index in range(row + 1):
        root.grid_rowconfigure(index, weight=1)

    def on_enter(event):
        calculate_result()

    entry.bind("<Return>", on_enter)
    root.mainloop()


if __name__ == "__main__":
    create_calculator()
