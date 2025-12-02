#!/usr/bin/env python3
"""
MiniLang: Lexer -> Recursive-descent Parser -> Semantic Analyzer -> Interpreter

Supports:
- Data types: int, float
- Keywords: print, if, else, end, input
- Operators: +, -, *, /, =  (assignment), <, >
- Identifiers: letter followed by letters/digits/underscore
- Literals: integers and floats
- Statements: variable declaration with initialization (int x = 5),
  assignment (x = expr), print expr, if ... else ... end

Now includes:
- Runtime input: input keyword usable in expressions
- Semantic analyzer treats input as unknown ("input") so init/assign is allowed and final type checked at runtime
"""

import re
import sys
from typing import List, Tuple, Optional, Dict, Any


Token = Tuple[str, str, int]  # (type, lexeme, line)

TOKEN_SPECIFICATION = [
    ("NEWLINE", r"\n"),
    ("SKIP", r"[ \t\r]+"),
    # keyword
    ("INT_KW", r"\bint\b"),
    ("FLOAT_KW", r"\bfloat\b"),
    ("PRINT_KW", r"\bprint\b"),
    ("IF_KW", r"\bif\b"),
    ("ELSE_KW", r"\belse\b"),
    ("END_KW", r"\bend\b"),
    ("INPUT_KW", r"\binput\b"),      # input keyword
    # operators
    ("PLUS", r"\+"),
    ("MINUS", r"-"),
    ("STAR", r"\*"),
    ("SLASH", r"/"),
    ("LT", r"<"),
    ("GT", r">"),
    ("ASSIGN", r"="),
    # literals
    ("FLOAT_LIT", r"\b\d+\.\d+\b"),
    ("INT_LIT", r"\b\d+\b"),
    # identifiers
    ("ID", r"\b[A-Za-z_][A-Za-z0-9_]*\b"),
    # exception error
    ("MISMATCH", r"."),
]

MASTER_RE = re.compile("|".join("(?P<%s>%s)" % pair for pair in TOKEN_SPECIFICATION))


def tokenize(code: str) -> List[Token]:
    tokens: List[Token] = []
    line = 1
    pos = 0
    mo = MASTER_RE.match
    while pos < len(code):
        m = mo(code, pos)
        if not m:
            raise SyntaxError(f"Unexpected character at line {line}: {code[pos]!r}")
        kind = m.lastgroup
        lex = m.group()
        if kind == "NEWLINE":
            line += 1
        elif kind == "SKIP":
            pass
        elif kind == "MISMATCH":
            raise SyntaxError(f"Unexpected token {lex!r} at line {line}")
        else:
            tokens.append((kind, lex, line))
        pos = m.end()
    tokens.append(("EOF", "", line))
    return tokens

class ASTNode:
    pass

class Program(ASTNode):
    def __init__(self, statements: List[ASTNode]):
        self.statements = statements

class VarDecl(ASTNode):
    def __init__(self, var_type: str, name: str, expr: ASTNode, line: int):
        self.var_type = var_type
        self.name = name
        self.expr = expr
        self.line = line

class Assignment(ASTNode):
    def __init__(self, name: str, expr: ASTNode, line: int):
        self.name = name
        self.expr = expr
        self.line = line

class PrintStmt(ASTNode):
    def __init__(self, expr: ASTNode, line: int):
        self.expr = expr
        self.line = line

class IfStmt(ASTNode):
    def __init__(self, cond: ASTNode, then_body: List[ASTNode], else_body: Optional[List[ASTNode]], line: int):
        self.cond = cond
        self.then_body = then_body
        self.else_body = else_body
        self.line = line

class BinOp(ASTNode):
    def __init__(self, left: ASTNode, op: str, right: ASTNode, line: int):
        self.left = left
        self.op = op
        self.right = right
        self.line = line

class Literal(ASTNode):
    def __init__(self, value: Any, typ: str, line: int):
        self.value = value
        self.typ = typ
        self.line = line

class VarRef(ASTNode):
    def __init__(self, name: str, line: int):
        self.name = name
        self.line = line

class InputNode(ASTNode):
    def __init__(self, line: int):
        self.line = line

class ParserError(Exception):
    pass

class Parser:
    def __init__(self, tokens: List[Token]):
        self.tokens = tokens
        self.pos = 0

    def current(self) -> Token:
        return self.tokens[self.pos]

    def accept(self, *expected_types) -> Optional[Token]:
        tok_type, lex, line = self.current()
        if tok_type in expected_types:
            self.pos += 1
            return (tok_type, lex, line)
        return None

    def expect(self, *expected_types) -> Token:
        tok = self.current()
        if tok[0] in expected_types:
            self.pos += 1
            return tok
        raise ParserError(f"Expected one of {expected_types}, got {tok} at line {tok[2]}")

    def parse(self) -> Program:
        stmts = []
        while self.current()[0] != "EOF":
            stmts.append(self.parse_statement())
        return Program(stmts)

    def parse_statement(self) -> ASTNode:
        tok = self.current()
        if tok[0] in ("INT_KW", "FLOAT_KW"):
            return self.parse_vardecl()
        elif tok[0] == "ID":
            return self.parse_assignment()
        elif tok[0] == "PRINT_KW":
            return self.parse_print()
        elif tok[0] == "IF_KW":
            return self.parse_if()
        else:
            raise ParserError(f"Unexpected token {tok} at line {tok[2]}")

    def parse_vardecl(self) -> VarDecl:
        t = self.expect("INT_KW", "FLOAT_KW")
        var_type = "int" if t[0] == "INT_KW" else "float"
        idtok = self.expect("ID")
        self.expect("ASSIGN")
        expr = self.parse_expr()
        return VarDecl(var_type, idtok[1], expr, t[2])

    def parse_assignment(self) -> Assignment:
        idtok = self.expect("ID")
        self.expect("ASSIGN")
        expr = self.parse_expr()
        return Assignment(idtok[1], expr, idtok[2])

    def parse_print(self) -> PrintStmt:
        pt = self.expect("PRINT_KW")
        expr = self.parse_expr()
        return PrintStmt(expr, pt[2])

    def parse_if(self) -> IfStmt:
        iftok = self.expect("IF_KW")
        left = self.parse_expr()
        op_tok = self.expect("LT", "GT")
        right = self.parse_expr()
        cond = BinOp(left, op_tok[1], right, op_tok[2])
        then_stmts = []
        else_stmts = None
        while True:
            cur = self.current()
            if cur[0] == "ELSE_KW":
                self.expect("ELSE_KW")
                else_stmts = []
                while True:
                    if self.current()[0] == "END_KW":
                        break
                    else_stmts.append(self.parse_statement())
            if self.current()[0] == "END_KW":
                self.expect("END_KW")
                break
            then_stmts.append(self.parse_statement())
        return IfStmt(cond, then_stmts, else_stmts, iftok[2])

    def parse_expr(self) -> ASTNode:
        node = self.parse_term()
        while self.current()[0] in ("PLUS", "MINUS"):
            op = self.expect("PLUS", "MINUS")
            right = self.parse_term()
            node = BinOp(node, op[1], right, op[2])
        return node

    def parse_term(self) -> ASTNode:
        node = self.parse_factor()
        while self.current()[0] in ("STAR", "SLASH"):
            op = self.expect("STAR", "SLASH")
            right = self.parse_factor()
            node = BinOp(node, op[1], right, op[2])
        return node

    def parse_factor(self) -> ASTNode:
        tok = self.current()

        if tok[0] == "INT_LIT":
            self.pos += 1
            return Literal(int(tok[1]), "int", tok[2])

        elif tok[0] == "FLOAT_LIT":
            self.pos += 1
            return Literal(float(tok[1]), "float", tok[2])

        elif tok[0] == "ID":
            self.pos += 1
            return VarRef(tok[1], tok[2])

        elif tok[0] == "INPUT_KW":
            self.pos += 1
            return InputNode(tok[2])

        elif tok[0] == "MINUS":
            op = self.expect("MINUS")
            fac = self.parse_factor()
            zero = Literal(0, "int", op[2])
            return BinOp(zero, "-", fac, op[2])

        else:
            raise ParserError(f"Unexpected token in expression: {tok} at line {tok[2]}")

class SemanticError(Exception):
    pass

class Symbol:
    def __init__(self, name: str, typ: str):
        self.name = name
        self.typ = typ

class SemanticAnalyzer:
    def __init__(self):
        self.symbols: Dict[str, Symbol] = {}

    def analyze(self, node: ASTNode):
        if isinstance(node, Program):
            for s in node.statements:
                self.analyze(s)

        elif isinstance(node, VarDecl):
            if node.name in self.symbols:
                raise SemanticError(f"Variable '{node.name}' already declared (line {node.line})")
            expr_type = self.analyze_expr(node.expr)
            # Allow input (unknown) to initialize int/float; only reject known float -> int narrowing
            if expr_type == "float" and node.var_type == "int":
                raise SemanticError(f"Cannot initialize int '{node.name}' with float at line {node.line}")
            self.symbols[node.name] = Symbol(node.name, node.var_type)

        elif isinstance(node, Assignment):
            if node.name not in self.symbols:
                raise SemanticError(f"Assignment to undeclared variable '{node.name}' at line {node.line}")
            var_type = self.symbols[node.name].typ
            expr_type = self.analyze_expr(node.expr)
            # Allow 'input' (unknown) to be assigned; but reject known float -> int
            if expr_type == "float" and var_type == "int":
                raise SemanticError(f"Cannot assign float to int variable '{node.name}' at line {node.line}")

        elif isinstance(node, PrintStmt):
            self.analyze_expr(node.expr)

        elif isinstance(node, IfStmt):
            cond_type = self.analyze_expr(node.cond)
            if not isinstance(node.cond, BinOp) or node.cond.op not in ("<", ">"):
                raise SemanticError(f"Invalid if condition at line {node.line}. Use '<' or '>'.")

            old_symbols = dict(self.symbols)
            for s in node.then_body:
                self.analyze(s)
            self.symbols = dict(old_symbols)

            if node.else_body is not None:
                for s in node.else_body:
                    self.analyze(s)
                self.symbols = dict(old_symbols)

        else:
            raise SemanticError(f"Unhandled node: {node}")

    def analyze_expr(self, expr: ASTNode) -> str:
        if isinstance(expr, Literal):
            return expr.typ

        elif isinstance(expr, VarRef):
            if expr.name not in self.symbols:
                raise SemanticError(f"Use of undeclared variable '{expr.name}' at line {expr.line}")
            return self.symbols[expr.name].typ

        elif isinstance(expr, InputNode):
            # input value unknown until runtime
            return "input"

        elif isinstance(expr, BinOp):
            lt = self.analyze_expr(expr.left)
            rt = self.analyze_expr(expr.right)
            # arithmetic operators: if either side is 'input' keep it 'input' (unknown)
            if expr.op in ("+", "-", "*", "/"):
                if lt == "input" or rt == "input":
                    return "input"
                if lt == "float" or rt == "float":
                    return "float"
                return "int"
            elif expr.op in ("<", ">"):
                # relational returns int
                return "int"

        raise SemanticError(f"Unknown expression: {expr}")

class RuntimeError_(Exception):
    pass

class Interpreter:
    def __init__(self):
        self.env: Dict[str, Tuple[Any, str]] = {}

    def run(self, program: Program):
        for stmt in program.statements:
            self.exec_stmt(stmt)

    def exec_stmt(self, stmt: ASTNode):
        if isinstance(stmt, VarDecl):
            val, typ = self.eval_expr(stmt.expr)
            # runtime check: cannot initialize int with float
            if stmt.var_type == "int" and typ == "float":
                raise RuntimeError_(f"Type mismatch: initializing int with float at line {stmt.line}")
            if stmt.var_type == "int":
                val = int(val)
                typ = "int"
            else:
                val = float(val)
                typ = "float"
            self.env[stmt.name] = (val, typ)

        elif isinstance(stmt, Assignment):
            if stmt.name not in self.env:
                raise RuntimeError_(f"Assignment to undeclared variable '{stmt.name}' at line {stmt.line}")
            val, typ = self.eval_expr(stmt.expr)
            declared = self.env[stmt.name][1]
            if declared == "int" and typ == "float":
                raise RuntimeError_(f"Cannot assign float to int '{stmt.name}' at line {stmt.line}")
            if declared == "int":
                val = int(val)
                typ = "int"
            else:
                val = float(val)
                typ = "float"
            self.env[stmt.name] = (val, typ)

        elif isinstance(stmt, PrintStmt):
            val, t = self.eval_expr(stmt.expr)
            print(val)

        elif isinstance(stmt, IfStmt):
            cond_val, cond_typ = self.eval_expr(stmt.cond)
            if cond_val:
                for s in stmt.then_body:
                    self.exec_stmt(s)
            else:
                if stmt.else_body:
                    for s in stmt.else_body:
                        self.exec_stmt(s)

        else:
            raise RuntimeError_(f"Unknown statement type: {stmt}")

    def eval_expr(self, expr: ASTNode) -> Tuple[Any, str]:
        if isinstance(expr, Literal):
            return expr.value, expr.typ

        elif isinstance(expr, VarRef):
            if expr.name not in self.env:
                raise RuntimeError_(f"Use of undeclared variable '{expr.name}' at line {expr.line}")
            return self.env[expr.name]

        elif isinstance(expr, InputNode):
            raw = input("Enter value: ")
            # simple heuristic: if contains a dot, treat as float; else int
            if "." in raw:
                try:
                    return float(raw), "float"
                except ValueError:
                    raise RuntimeError_(f"Invalid numeric input at line {expr.line}")
            else:
                try:
                    return int(raw), "int"
                except ValueError:
                    # maybe they entered something like "3e2" or invalid integer; try float
                    try:
                        return float(raw), "float"
                    except ValueError:
                        raise RuntimeError_(f"Invalid numeric input at line {expr.line}")

        elif isinstance(expr, BinOp):
            lv, lt = self.eval_expr(expr.left)
            rv, rt = self.eval_expr(expr.right)
            if expr.op == "+":
                res = lv + rv
            elif expr.op == "-":
                res = lv - rv
            elif expr.op == "*":
                res = lv * rv
            elif expr.op == "/":
                res = lv / rv
            elif expr.op == "<":
                res = 1 if lv < rv else 0
            elif expr.op == ">":
                res = 1 if lv > rv else 0
            else:
                raise RuntimeError_(f"Unknown operator '{expr.op}' at line {expr.line}")
            if expr.op in ("<", ">"):
                return res, "int"
            # if any operand is float or result is float -> float, else int
            if isinstance(res, float) or lt == "float" or rt == "float":
                return float(res), "float"
            return int(res), "int"

        else:
            raise RuntimeError_(f"Unknown expression: {expr}")

EXAMPLE = """int x = input
float y = x + 3.5
print y
"""

def compile_and_run(source: str, debug: bool = False):
    try:
        tokens = tokenize(source)
    except SyntaxError as e:
        print("Lexical error:", e)
        return
    if debug:
        print("Tokens:", tokens)
    try:
        parser = Parser(tokens)
        program = parser.parse()
    except ParserError as e:
        print("Syntax error:", e)
        return
    try:
        sem = SemanticAnalyzer()
        sem.analyze(program)
    except SemanticError as e:
        print("Semantic error:", e)
        return
    try:
        interp = Interpreter()
        interp.run(program)
    except RuntimeError_ as e:
        print("Runtime error:", e)
        return

if __name__ == "__main__":
    if len(sys.argv) > 1:
        path = sys.argv[1]
        with open(path, "r") as f:
            src = f.read()
        compile_and_run(src)
    else:
        print("Running example MiniLang program with input support:")
        print(EXAMPLE.strip())
        print("\nProgram output:")
        compile_and_run(EXAMPLE)
