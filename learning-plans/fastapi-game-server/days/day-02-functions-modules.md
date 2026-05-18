# Day 02 — Functions, Modules, Packages

> Plan index: [plan.md](../plan.md) · Tracker: [tracker.md](../tracker.md)
> Previous: [Day 01 — Python Setup](./day-01-python-setup.md) · Next: [Day 03 — Classes, Dataclasses, Type Hints](./day-03-classes-dataclasses.md)

**Phase:** 1 — Python Foundations

**Measurable goal:** Split a single-file program into 2 modules inside a package and import across them without sys.path hacks. Use `if __name__ == "__main__":` correctly.

## Background Theory

> Read this section through end-to-end. It is written to teach the concept, not to point you at a source. References at the end of each section are optional further reading — you should NOT need to open them to do today's exercises.

### Functions, args/kwargs, and Defaults

A Python function is declared with `def`, no return-type required, and arguments are bound by both *position* and *name* — every parameter is simultaneously a positional and a keyword argument unless you mark otherwise. So `def clamp(s, lo, hi):` can be called as `clamp(150, 0, 100)` or `clamp(s=150, lo=0, hi=100)` or any mix where positional come first. Coming from C#, this is like every parameter automatically having the named-argument syntax `clamp(s: 150, lo: 0, hi: 100)` enabled.

Defaults look familiar: `def clamp(s, lo=0, hi=100):`. The crucial gotcha — **default values are evaluated once, when the `def` runs, not on every call**. So `def add(x, lst=[])` creates one shared list reused across every call that omits `lst`. Use `lst=None` and assign inside, like `if lst is None: lst = []`.

For variadic args, Python uses `*args` (extra positionals collected into a tuple) and `**kwargs` (extra keywords collected into a dict):

```python
def log(level, *args, **kwargs):
    print(level, args, kwargs)

log("INFO", "user", "joined", room=42, vip=True)
# INFO ('user', 'joined') {'room': 42, 'vip': True}
```

The opposite operation is unpacking at the call site: `log(*my_list, **my_dict)` spreads them. This is the rough equivalent of C#'s `params object[]` plus an imagined `params Dictionary<string, object>`, and you'll see it everywhere in FastAPI dependency wiring.

The one practical fact for today: positional/keyword are the same thing at definition time, defaults evaluate once, and `*args/**kwargs` collect leftovers.

*Reference: <https://docs.python.org/3/tutorial/controlflow.html#defining-functions>*

### First-class Functions and Closures

In Python, every function is itself an object you can pass around, store in a list, or return from another function. This is the same first-class-function treatment as C# `Func<T>`/`Action`/delegates and Java's `Function<T,R>` / lambdas — except Python doesn't make you name a delegate type. A reference to the function *is* the callable.

```python
def add(a, b): return a + b

ops = [add, lambda a, b: a - b]
print(ops[0](2, 3))   # 5
print(ops[1](2, 3))   # -1
```

A *closure* is a function that captures variables from the surrounding scope and keeps them alive after that scope returns. Same idea as a C# lambda capturing a local:

```python
def make_multiplier(k):
    def inner(x):
        return x * k        # k is captured from the enclosing scope
    return inner

double = make_multiplier(2)
print(double(10))        # 20
```

`k` lives on inside `double` even though `make_multiplier` already returned. To rebind a captured variable (rare, but happens) you use the `nonlocal` keyword inside the inner function.

You'll lean on this pattern when FastAPI wants you to register handlers and Pydantic wants validators-as-callables.

The one practical fact for today: functions are values; defining a function inside another function captures its enclosing scope.

*Reference: <https://docs.python.org/3/reference/compound_stmts.html#function-definitions>*

### Modules, Packages, `__init__.py`, and Imports

A *module* is a single `.py` file. A *package* is a folder containing an `__init__.py` file (which can be empty) — that file is what tells Python "treat this folder as an importable namespace". Anything in the folder becomes `package.module`. This is roughly the C# concept of a namespace plus an assembly, glued to the directory layout.

```
gameutil/
├── __init__.py
├── scores.py        # contains clamp_score
└── strings.py       # contains slugify
```

From outside the package, you import with the full dotted path: `from gameutil.scores import clamp_score`. Inside the package, you can use a *relative* import: in `gameutil/cli.py` you can write `from .scores import clamp_score` — the leading dot means "the package this file lives in". Two dots means "parent package".

Absolute imports (`from gameutil.scores import …`) are the recommended default — they keep working if you move a file. Relative imports (`from .scores import …`) are fine inside one tightly-coupled package. Mixing them in the same project is normal.

The most important thing to know early: **never run a file inside a package as `python gameutil/cli.py`** — that breaks relative imports because Python doesn't know which package it's part of. Use `python -m gameutil.cli` instead. The `-m` flag tells the interpreter "find this module on `sys.path` and run it as a module", which sets the package context correctly.

The one practical fact for today: a folder + `__init__.py` = a package, and `python -m package.module` is the safe way to run a file that lives inside one.

*Reference: <https://docs.python.org/3/tutorial/modules.html>*

### The `if __name__ == "__main__":` Idiom

Every module has a built-in string variable `__name__`. When you `import gameutil.cli`, the interpreter sets `__name__` inside that module to `"gameutil.cli"`. When you instead run that same file as a script — `python -m gameutil.cli` — Python sets `__name__` to the special value `"__main__"`. That is the only difference between "this file was imported" and "this file was launched as the entry point".

The idiom uses that to gate code that should only run when the file is the entry point:

```python
# gameutil/cli.py
import sys
from .scores import clamp_score

def main():
    raw = sys.argv[1]
    print(clamp_score(int(raw), 0, 100))

if __name__ == "__main__":
    main()
```

Without the guard, `import gameutil.cli` from anywhere else (including pytest's discovery) would *execute* `main()` as a side effect of importing — printing things, reading argv, possibly crashing. The guard is the Python equivalent of having a `static void Main()` only run when the assembly is launched directly, not when another assembly references it.

The one practical fact for today: top-level code runs on import; wrap your script entrypoint in `if __name__ == "__main__":` so importers don't trigger it.

*Reference: <https://docs.python.org/3/library/__main__.html>*

## Best Practices

> Senior staff voice. Compressed judgment on how we usually structure Python packages and entry points in real backend services — not a second teaching pass on the theory above.

- **Absolute imports by default; relatives only inside one tightly-coupled package.** `from gameutil.scores import clamp_score` survives refactors and grep cleanly. Relative imports look elegant until you move a file and three siblings break — keep them for the rare case where the package is genuinely a unit.
- **Run anything inside a package with `python -m`, never `python path/to/file.py`.** Direct-path execution sets `__name__` to `__main__` *without* a package context, so relative imports blow up and `sys.path` ends up wrong. `python -m gameutil.cli` is the only correct invocation.
- **Mutable defaults are a footgun — use `None` and assign inside.** `def f(x, items=[])` shares one list across every call. The pattern `def f(x, items=None): items = items or []` is the standard fix; treat any default-arg list/dict/set in a code review as a bug until proven otherwise.
- **Every script-shaped file gets `if __name__ == "__main__":`.** Top-level code runs on import, and pytest discovery imports things. Without the guard, importing your CLI module from a test runs the CLI as a side effect — the failure mode is "tests print garbage and read argv".
- **Reach for `*args`/`**kwargs` sparingly; named parameters read better.** A function with explicit parameters is self-documenting; one that swallows `**kwargs` and forwards is a black box. The legitimate use is *wrapping* another function (decorators, middleware) where you genuinely don't want to know.

## Exercises

### 1. Reproduce — Package layout
- **Task:** Create `gameutil/__init__.py`, `gameutil/scores.py` (function `clamp_score(s: int, lo: int, hi: int) -> int`), `gameutil/strings.py` (function `slugify(s: str) -> str`). Add `tests/test_gameutil.py` covering both.
- **Definition of Done:** `pytest -q` passes; running `python -c "from gameutil.scores import clamp_score; print(clamp_score(150, 0, 100))"` prints `100`.
- **Acceptance Criteria:**
  - [ ] No relative-import errors.
  - [ ] Tests import via `from gameutil.scores import clamp_score`, not from a relative path.
  - [ ] `slugify` lowercases and replaces spaces with hyphens.

### 2. Reapply — CLI entrypoint
- **Task:** Add `gameutil/cli.py` with a `main()` function that reads a score from `sys.argv[1]` and prints the clamped value. Guard with `if __name__ == "__main__":`. Run with `python -m gameutil.cli 250`.
- **Definition of Done:** Command above prints `100` (assuming default range 0-100).
- **Acceptance Criteria:**
  - [ ] `python -m gameutil.cli 250` outputs `100`.
  - [ ] Importing `gameutil.cli` does NOT execute `main()`.

## Self-Check

- Remove `if __name__ == "__main__":` and observe what changes when you import. Restore it.
