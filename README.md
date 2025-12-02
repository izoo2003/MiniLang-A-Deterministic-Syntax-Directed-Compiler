# 📘 MiniLang: A Deterministic Syntax-Directed Micro-Compiler

MiniLang is a small, typed educational programming language designed to demonstrate the essential phases of compiler construction.
This project implements a complete **lexical analyzer, recursive-descent parser, semantic analyzer, and interpreter**, all written in Python.
The language includes typed variable declarations, arithmetic expressions, conditionals, print statements, and real-time user input.

---

## 🚀 Features

* **Static typing:** `int` and `float`
* **Variable declarations & assignments**
* **Arithmetic expressions:** `+  -  *  /`
* **Relational operators:** `<  >`
* **Conditional branching:** `if / else / end`
* **Runtime user input:** `input x`
* **Symbol table with type checking**
* **Semantic validation (undeclared vars, type mismatches)**
* **Interpreter for program execution**

---

## 🧩 Example MiniLang Program

```minilang
int x
input x

float y = x + 3.5

if y > 8
    print y
else
    print 0
end
```

### **Sample Output**

```
8.5
```

---

## 🛠️ Compiler Architecture

MiniLang follows the classical compiler pipeline:

### 1️⃣ **Lexical Analyzer (Scanner)**

* Implemented using Python `re` module
* Tokenizes keywords, identifiers, literals, operators, and delimiters
* Reports invalid or unknown tokens

### 2️⃣ **Syntax Analyzer (Parser)**

* Fully recursive-descent parser
* Implements grammar rules manually
* Builds an Abstract Syntax Tree (AST)
* Detects syntax violations & unexpected tokens

### 3️⃣ **Semantic Analyzer**

* Symbol table construction
* Type checking for:

  * Declarations
  * Assignments
  * Arithmetic operations
  * Conditionals
  * User input
* Detects:

  * Redeclared variables
  * Undeclared variables
  * Type mismatches
  * Invalid operations

### 4️⃣ **Interpreter**

* Executes the AST in order
* Evaluates expressions using runtime values
* Handles input and conditional logic
* Prints output to console

---

## 📌 Supported Grammar (Simplified)

```
program     → stmt_list
stmt_list   → stmt*
stmt        → decl | assign | print | if_stmt | input

decl        → ("int" | "float") IDENT ("=" expr)?
assign      → IDENT "=" expr
print       → "print" expr
input       → "input" IDENT
if_stmt     → "if" expr stmt_list ("else" stmt_list)? "end"

expr        → term (("+" | "-") term)*
term        → factor (("*" | "/") factor)*
factor      → NUMBER | IDENT | "(" expr ")"
```

---

## ▶️ Running the Compiler

### **1. Ensure Python 3.x is installed**

Verify using:

```bash
python --version
```

### **2. Run the MiniLang compiler**

Your program is embedded inside `minilang.py`.

```bash
python minilang.py
```

The compiler will:

1. Scan
2. Parse
3. Validate semantics
4. Prompt for input
5. Execute the program

---

## ✨ Input Behavior

MiniLang supports **real-time user input** via:

```
input x
```

Input rules:

* Integers (`5`, `-3`) → stored as `int`
* Floats (`3.5`, `-7.2`) → stored as `float`
* If variable is declared as `int`, float input triggers a type error
* `float` variables accept both int and float values

---

## 🧪 Error Handling Examples

### ❌ Using undeclared variables

```
x = 5
```

Error:

```
Semantic error: Variable 'x' used before declaration
```

### ❌ Type mismatch

```
int x = 3.5
```

Output:

```
Semantic error: Cannot initialize int with float
```

---

## 📚 Educational Value

MiniLang demonstrates:

* Tokenization
* Grammar design
* Recursive-descent parsing
* AST construction
* Semantic analysis and type checking
* Symbol tables
* Runtime interpretation

It is ideal for compiler construction coursework and small language implementation experiments.

---

## 📝 Author

**Izaan Mujeeb — Compiler Construction Student**
Department of Computer Science

