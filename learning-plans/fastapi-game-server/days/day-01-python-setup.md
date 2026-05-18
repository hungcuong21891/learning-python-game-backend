# Day 01 — Python Setup and Syntax for the Experienced OOP Dev

> Plan index: [plan.md](../plan.md) · Tracker: [tracker.md](../tracker.md)
> Previous: — · Next: [Day 02 — Functions, Modules, Packages](./day-02-functions-modules.md)

**Phase:** 1 — Python Foundations

**Measurable goal:** Install Python 3.12, create and activate a virtual environment, install pytest, and write a passing test for a `temperature_celsius_to_fahrenheit(c)` function. Explain in 2 sentences how Python's variable binding differs from C# variable declaration.

## Background Theory

> Read this section through end-to-end. It is written to teach the concept, not to point you at a source. References at the end of each section are optional further reading — you should NOT need to open them to do today's exercises.

### Python Tooling and Why a Venv Matters

Python is shipped as one global interpreter that comes with one global `site-packages` folder. Every `pip install requests` you run goes into that one folder. If project A wants `requests==2.28` and project B wants `requests==2.31`, they fight, and the loser silently breaks at import time. Coming from .NET, this is the opposite of how NuGet works: in .NET, packages live next to the `.csproj` automatically. In Python, you must opt in to that isolation by creating a *virtual environment* — usually written "venv".

A venv is just a folder (we'll call ours `.venv`) containing its own `python` executable plus its own empty `site-packages`. When you "activate" the venv, your shell's `PATH` is rewritten so `python` and `pip` resolve to the ones inside `.venv` instead of the global one. Every `pip install` from then on lands inside the venv, leaving the global Python untouched.

The standard way to make one ships with Python itself, no extra tool needed:

```bash
python -m venv .venv          # create the folder
source .venv/bin/activate     # macOS/Linux
.venv\Scripts\activate        # Windows
python -m venv --help         # see options
```

`pyenv` (manages multiple Python versions) and `uv` (a faster pip replacement) are popular but optional. We will use the built-in `venv` because every machine that has Python has it, no extra install.

The one practical fact for today: after `python -m venv .venv` and activation, `which python` (Linux/macOS) or `where python` (Windows) should point inside `.venv`. If it doesn't, the venv is not active — every install you do will pollute the global interpreter.

*Reference: <https://docs.python.org/3/library/venv.html>*

### Pip and `requirements.txt`

`pip` is Python's package installer. `pip install foo` downloads the `foo` package from PyPI (the public index) and drops it into the active interpreter's `site-packages`. It is the rough equivalent of `dotnet add package` or `npm install`.

A project pins its dependencies in a plain text file conventionally named `requirements.txt`, one package per line:

```
pytest==8.3.3
httpx==0.27.2
```

Use `==` (exact pin), not `>=` (greater-or-equal), in production code. `>=` looks friendly but lets two installs on different days resolve to different versions — bug-by-Tuesday. Pinning makes the install reproducible. To install everything in the file: `pip install -r requirements.txt`. To capture what you currently have: `pip freeze > requirements.txt`.

The one practical fact for today: `requirements.txt` lives at the project root and lists exact versions. The venv consumes it; the venv is not committed to git, but `requirements.txt` is.

*Reference: <https://pip.pypa.io/en/stable/user_guide/>*

### Names vs Variables

This is the single biggest mental shift coming from C# / Java.

In C#, `int x = 5;` declares a *variable* named `x` of *type* `int`, and 5 is the value stored in that slot. The slot is typed at compile time. Reassigning `x = "hello"` is a compile error.

In Python, `x = 5` does not declare anything. It *binds* the **name** `x` to an existing **object** (the integer 5). The name is a label. The object lives somewhere in memory and carries its own type. Names have no type; objects do. That means:

```python
x = 5            # name x bound to int object 5
x = "hello"      # name x now bound to str object "hello"; perfectly legal
x = [1, 2, 3]    # rebound to a list
```

There is no compile-time type checker complaining. Type *hints* (next concept) are optional annotations, ignored at runtime by default. Two names can also point at the same object:

```python
a = [1, 2, 3]
b = a            # b is the SAME list, not a copy
b.append(4)
print(a)         # [1, 2, 3, 4] — surprised? mutating through b changes a
```

This is "reference semantics for everything". Numbers and strings *feel* like value types only because they are immutable — you cannot mutate them in place, only rebind to a new object.

The one practical fact for today: assigning a name does not create a slot, it binds a label. Two labels can point at one object; mutating through one is visible through the other.

*Reference: <https://docs.python.org/3/reference/executionmodel.html#binding-of-names>*

### Built-in Types

Python's everyday types are: `int`, `float`, `str`, `bool`, `None` (singleton, the equivalent of `null`), `list` (mutable ordered sequence — like C# `List<T>`), `dict` (hash map — like `Dictionary<K,V>`), `tuple` (immutable ordered sequence — like a positional record), `set` (unordered unique collection — like `HashSet<T>`).

```python
n = 42                   # int (arbitrary precision, no overflow)
pi = 3.14                # float (IEEE 754 double)
name = "Hùng"            # str (always Unicode)
flag = True              # bool — note capital T
nothing = None           # the only "null" Python has
nums = [1, 2, 3]         # list — mutable
point = (1, 2)           # tuple — immutable
ages = {"alice": 30}     # dict
unique = {1, 2, 3}       # set
```

Two surprises for a C# dev:
- `int` has no fixed width. `2 ** 200` just works, no `BigInteger` import.
- `str` is always Unicode. There is no `byte[] vs string` ambiguity at this layer; bytes have their own type called `bytes`.

The one practical fact for today: prefer `list` for "stuff I will append to", `tuple` for "fixed-shape record", `dict` for "key→value lookup". You will reach for these constantly.

*Reference: <https://docs.python.org/3/library/stdtypes.html>*

### Truthiness and `is` vs `==`

Python lets you put almost anything in a boolean context (`if x:`, `while x:`). The rule, called "truthiness":

- Falsy: `False`, `None`, `0`, `0.0`, `""`, `[]`, `{}`, `set()`, `()` — the empties.
- Truthy: everything else.

So `if my_list:` is the idiomatic "if the list has items". Coming from C#, you would write `if (myList.Count > 0)`; Python asks you to drop the `.Count > 0` and trust the truthiness rule. It applies to every container.

`==` and `is` are different operators:
- `a == b` asks "do these two compare equal?" (calls `__eq__`).
- `a is b` asks "are these two the *same object* in memory?" (identity check, like `Object.ReferenceEquals` in C#).

```python
a = [1, 2]
b = [1, 2]
a == b   # True — same contents
a is b   # False — two different list objects
```

You almost always want `==`. The one place `is` is correct is comparing to singletons, especially `None`: write `if x is None:`, never `if x == None:`. Linters will complain about the latter.

The one practical fact for today: use `is` only against `None`/`True`/`False`; everywhere else use `==`.

*Reference: <https://docs.python.org/3/library/stdtypes.html#truth-value-testing>*

### Type Hints (PEP 484)

Python lets you annotate parameters and return types. They look familiar coming from TypeScript or Kotlin:

```python
def temperature_celsius_to_fahrenheit(c: float) -> float:
    return c * 9 / 5 + 32
```

The crucial gotcha: by default, **Python does not enforce these at runtime**. Calling the function with a string still works at the interpreter level — it will only blow up if and when an arithmetic operation on the wrong type fails. The hints are documentation for humans and for static-analysis tools (`mypy`, `pyright`, your IDE). Pydantic — which we'll use heavily later — is a library that *does* enforce them at runtime, but plain functions don't.

You will see these forms:
- `list[int]`, `dict[str, float]` — generic containers (Python 3.9+).
- `int | None` — union type, "either int or None" (3.10+).
- `Optional[int]` — older spelling for `int | None`.

The one practical fact for today: write type hints on every function signature you publish; they cost almost nothing and pay back when you read your own code in a month.

*Reference: <https://docs.python.org/3/library/typing.html>*

### Pytest Basics

`pytest` is the de-facto Python test runner. The mental model is one notch simpler than xUnit/NUnit/JUnit: there are no `[Test]` attributes, no test classes required. A test is just a function whose name starts with `test_`, in a file whose name starts with `test_`, that uses bare `assert`.

```python
# tests/test_temperature.py
from temperature import temperature_celsius_to_fahrenheit

def test_freezing():
    assert temperature_celsius_to_fahrenheit(0) == 32

def test_boiling():
    assert temperature_celsius_to_fahrenheit(100) == 212
```

Run them with:

```bash
pytest -q          # quiet mode, one dot per pass
pytest -v          # verbose, lists each test
pytest tests/test_temperature.py::test_freezing   # one specific test
```

Discovery is automatic: pytest walks the working directory looking for `test_*.py` files and `test_*` functions. If a test fails, pytest prints the failed `assert` along with the values on each side — you almost never need to write a custom assertion message.

The one practical fact for today: `assert actual == expected`, run `pytest -q`, read the diff in the failure output.

*Reference: <https://docs.pytest.org/en/stable/getting-started.html>*

## Best Practices

> Senior staff voice. Compressed judgment on how we usually run Python project bootstrap in real backend services — not a second teaching pass on the theory above.

- **One venv per project, never share interpreters across repos.** `.venv` at the repo root, `.venv/` in `.gitignore`, `requirements.txt` committed. Cross-project venvs save five seconds of setup and cost you a week the first time two services need different SQLAlchemy versions.
- **Pin exactly with `==`; use `>=` only for libraries you publish, never for apps.** App reproducibility comes from the lockfile, not from goodwill. If you outgrow `pip freeze`, jump straight to `uv pip compile` or `pip-tools` — don't stop at "mostly pinned".
- **`if x is None` for null checks, `if x:` for emptiness, and never confuse the two.** A list with `[0]` in it is truthy; an empty list is falsy; `None` is falsy too. Mixing "is this set?" with "is this populated?" is the source of half of the "why did this branch fire?" bugs in junior code.
- **Type hint every signature you publish, even when nothing enforces it.** The hints are documentation that your IDE actually reads, and the moment you add Pydantic/FastAPI later they become runtime contracts. The cost is one line per function; the payoff is permanent.
- **`pytest -q` belongs in pre-commit/pre-push, not in your head.** A test you remember to run is a test you forget to run. Wire it into a hook on day one — the friction of "I'll do it before pushing" decays to zero within a week.

## Exercises

### 1. Reproduce — Project bootstrap
- **Task:** In a fresh folder `game-backend/`, create a venv, activate it, install pytest, and add `requirements.txt` listing pytest pinned by version.
- **Definition of Done:** `python --version` reports 3.12.x inside the venv; `pip list` shows pytest; `requirements.txt` is committed (or shown to teacher).
- **Acceptance Criteria:**
  - [ ] Venv lives in `game-backend/.venv`.
  - [ ] `requirements.txt` pins pytest with `==` not `>=`.
  - [ ] Learner explains in one sentence why a venv beats global pip install.

### 2. Reproduce — First function and test
- **Task:** Write `temperature.py` with `temperature_celsius_to_fahrenheit(c: float) -> float` and `tests/test_temperature.py` with three pytest tests.
- **Definition of Done:** `pytest -q` passes from inside the venv.
- **Acceptance Criteria:**
  - [ ] Test for `0` → `32`.
  - [ ] Test for `100` → `212`.
  - [ ] Test for a negative input.
  - [ ] Function uses a type hint on parameter and return.

### 3. Reapply — Names vs C# variables write-up
- **Task:** In `notes/day-01.md`, write 2 sentences describing one concrete behavior in Python that would NOT happen in C# given identical-looking code (e.g., reassigning a name to a different type).
- **Definition of Done:** `notes/day-01.md` exists with at least 2 sentences and one short Python snippet.
- **Acceptance Criteria:**
  - [ ] Notes name a specific behavior, not a generic "Python is dynamic".
  - [ ] Snippet compiles and runs.

## Self-Check

- `pytest -q` shows `3 passed`.
- You can describe in 30 seconds what `python -m venv .venv` does and why.
