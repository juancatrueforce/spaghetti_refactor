# Spaghetti Code Refactoring Exercise

This folder contains a practical refactoring exercise that transforms intentionally messy
Python code into a clean, maintainable solution following SOLID principles and Python best
practices.

---

## Files

| File | Description |
|---|---|
| `process_data.py` | Original spaghetti code — intentionally broken |
| `process_data_refactored.py` | Fully refactored version |

---

## What Was Wrong with the Original Code

### 1. Global Variables
The original code used module-level global variables with single-letter names:

```python
l = []                        # a list of items — impossible to understand at a glance
d = {"u": "admin", "p": "12345"}  # credentials stored as a plain dict
```

Global mutable state makes code unpredictable: any function can modify `l` at any point,
making bugs hard to trace and tests nearly impossible to write.

---

### 2. Cryptic Naming
Functions and variables were named with single letters or meaningless abbreviations:

```python
def fn(a, b):   # What does this do? Add? Show? Save? All three.
    global l
    ...
```

Good names are the first form of documentation. A reader should understand what a variable
or function does without having to read its implementation.

---

### 3. One Function Doing Everything (God Function)
`fn()` handled three completely unrelated responsibilities — adding items, displaying them,
and writing them to disk — decided by a string argument `a`:

```python
def fn(a, b):
    if a == "add":
        ...
    elif a == "show":
        ...
    elif a == "save":
        ...
```

This violates the **Single Responsibility Principle**: a function should do one thing and
do it well. When logic is tangled like this, changing the save format risks breaking the
display logic, and so on.

---

### 4. No Error Handling on File I/O
The file was opened and written without any protection against failures:

```python
f = open("data.txt", "w")   # no context manager, no error handling
f.write(str(l))
f.close()
```

If the write fails (disk full, permission denied, etc.), the file handle is never closed,
potentially causing resource leaks or data corruption.

---

### 5. Hardcoded Credentials in Plain Text
Authentication logic compared user input directly against a hardcoded dictionary:

```python
d = {"u": "admin", "p": "12345"}

def check(u, p):
    if u == d["u"] and p == d["p"]:
        return True
```

This is a security risk: credentials embedded in source code end up in version control,
logs, and error traces. They cannot be rotated without changing and redeploying code.

---

### 6. Execution Code at Module Level
The login prompt and main loop ran as soon as the file was imported:

```python
u_in = input("User: ")   # executes on import — breaks any test or reuse
p_in = input("Pass: ")
...
```

This means the file cannot be imported as a module without triggering a full interactive
session, making unit testing impossible.

---

### 7. Dead Code
A function that was never called anywhere:

```python
def calculate_something_else(x):
    # This is never used
    res = 0
    for i in range(x):
        res += i
    return res
```

Dead code adds noise, confuses readers, and may hide unfinished features or abandoned ideas.

---

## What Was Done in the Refactored Version

### Separation of Responsibilities — Three Classes

The code was split into three classes, each owning a single concern:

```
AuthService  →  knows how to verify credentials
DataStore    →  knows how to store, display, and persist items
CLI          →  knows how to interact with the user
```

This follows the **Single Responsibility Principle (S in SOLID)**: if the storage format
changes, only `DataStore` is touched. If the UI moves to a web interface, only `CLI` is
replaced.

---

### Dependency Injection

`CLI` does not create its own `AuthService` or `DataStore`. They are passed in from the
outside:

```python
auth_service = AuthService(username="admin", password="12345")
data_store = DataStore()
app = CLI(auth_service=auth_service, data_store=data_store)
```

This follows the **Dependency Inversion Principle (D in SOLID)**: high-level modules
depend on abstractions, not concrete implementations. It also makes the code trivially
testable — you can pass a mock `AuthService` in tests without touching the CLI code.

---

### Descriptive Naming

Every identifier now communicates its intent:

| Before | After | Why |
|---|---|---|
| `l` | `_items` | A list of stored items |
| `d` | `_username` / `_password` | Explicit credential fields |
| `fn(a, b)` | `add_item()`, `show_items()`, `save_to_file()` | One name per responsibility |
| `check(u, p)` | `authenticate(username, password)` | Clear verb + clear parameters |

---

### Safe File Handling with Context Manager and Error Handling

```python
def save_to_file(self, filename: str = "data.txt") -> None:
    try:
        with open(filename, "w") as file:
            file.write(str(self._items))
        print(f"Data saved to '{filename}'.")
    except OSError as error:
        print(f"Error saving file: {error}")
```

- `with open(...)` guarantees the file is closed even if an exception occurs.
- `try/except OSError` catches permission errors, full disks, and similar I/O failures
  without crashing the whole application.

---

### Protected Entry Point

All execution logic is wrapped in the standard Python guard:

```python
if __name__ == "__main__":
    auth_service = AuthService(username="admin", password="12345")
    data_store = DataStore()
    app = CLI(auth_service=auth_service, data_store=data_store)
    app.run()
```

The file can now be imported as a module by tests or other scripts without triggering any
side effects.

---

### Input Validation

Empty values are rejected before being stored:

```python
value = input("Value: ").strip()
if value:
    self._store.add_item(value)
else:
    print("Value cannot be empty.")
```

---

### Dead Code Removed

`calculate_something_else()` was deleted entirely. If it has a future purpose, it belongs
in a dedicated module with a clear name and tests.

---

## SOLID Principles Applied — Summary

| Principle | Applied |
|---|---|
| **S** — Single Responsibility | Each class owns exactly one concern |
| **O** — Open/Closed | New commands can be added to `CLI` without modifying `DataStore` |
| **D** — Dependency Inversion | `CLI` receives its dependencies via constructor injection |

---

## Security Note

The refactored code still stores the password as a plain string for simplicity. In a
production system you should:

- Load credentials from environment variables or a secrets manager (e.g., AWS Secrets
  Manager, HashiCorp Vault).
- Store only a **hashed** password (e.g., using `bcrypt` or `argon2`) and compare hashes,
  never plain text.
- Never commit credentials to version control.
