# Day 04 — Iterables, Comprehensions, Exceptions, File I/O

> Plan index: [plan.md](../plan.md) · Tracker: [tracker.md](../tracker.md)
> Previous: [Day 03 — Classes, Dataclasses, Type Hints](./day-03-classes-dataclasses.md) · Next: [Day 05 — Async/Await, Coroutines, asyncio](./day-05-async-asyncio.md)

**Phase:** 1 — Python Foundations

**Measurable goal:** Read a CSV of leaderboard entries, filter by minimum score, group by player, and write a summary JSON. Handle missing-file and bad-row errors explicitly.

## Background Theory

> Read this section through end-to-end. It is written to teach the concept, not to point you at a source. References at the end of each section are optional further reading — you should NOT need to open them to do today's exercises.

### Comprehensions and Generator Expressions

A *comprehension* is Python's compact syntax for "build a collection by transforming/filtering an iterable". It is the rough equivalent of LINQ's `Select` + `Where`, but inline and more idiomatic than a for-loop:

```python
nums = [1, 2, 3, 4, 5]
squares = [n * n for n in nums]                  # list comprehension
evens   = [n for n in nums if n % 2 == 0]        # with filter
by_id   = {p.id: p for p in players}             # dict comprehension
unique  = {tag.lower() for tag in tags}          # set comprehension
```

The shape is `[expression for var in iterable if condition]`. Read it left-to-right: "give me `expression` for each `var` in `iterable`, where `condition`".

A *generator expression* uses parentheses instead of brackets: `(n * n for n in nums)`. It does not build the list eagerly — it yields one value at a time as something pulls on it. That matters for two reasons. First, memory: `sum(n * n for n in big_iterable)` never materialises a list. Second, you can pass a generator anywhere an iterable is expected — `sum(...)`, `max(...)`, `list(...)`, `for ... in ...`. This is the same lazy-evaluation distinction LINQ draws between `IEnumerable<T>` and `.ToList()`.

The one practical fact for today: use a list/dict/set comprehension when you need the whole collection; use a generator expression when something is going to consume it once and you want to skip the materialisation.

*Reference: <https://docs.python.org/3/tutorial/datastructures.html#list-comprehensions>*

### Iterating with `for`, `enumerate`, and `zip`

`for x in iterable:` works on *anything iterable* — lists, tuples, dicts (yields keys), sets, strings (yields characters), files (yields lines), generators, your own classes that implement `__iter__`. There is no C-style `for(int i = 0; i < n; i++)` form; if you need an index, you use `enumerate`:

```python
for i, name in enumerate(["alice", "bob", "carol"]):
    print(i, name)        # 0 alice / 1 bob / 2 carol

for i, name in enumerate(names, start=1):
    print(i, name)        # 1-based numbering
```

To walk two iterables in lockstep, use `zip`. It pairs them up element-by-element and stops at the shorter one (use `zip(a, b, strict=True)` on 3.10+ to error if lengths mismatch):

```python
players = ["alice", "bob"]
scores  = [100, 250]
for player, score in zip(players, scores):
    print(player, score)
```

When iterating a `dict`, you almost always want `.items()` to get `(key, value)` pairs:

```python
for player, score in {"alice": 100, "bob": 250}.items():
    print(player, score)
```

The one practical fact for today: never write `for i in range(len(xs))` — use `enumerate(xs)` for index+value, or `zip` to walk two sequences at once.

*Reference: <https://docs.python.org/3/tutorial/controlflow.html#for-statements>*

### Exceptions, `try/except/else/finally`, and Chaining

Python uses exceptions for the same control flow as C# and Java. The shape is similar but has two extra clauses worth knowing:

```python
try:
    raw = path.read_text()
    n = int(raw)
except FileNotFoundError:
    print("missing file")
    n = 0
except ValueError as e:
    print(f"bad number: {e}")
    n = 0
else:
    print("read and parsed OK")    # runs only if no exception was raised
finally:
    print("always runs, error or not")
```

`else` runs only when the `try` block completed without raising — useful when you want to scope "post-success" code separately from cleanup. `finally` runs no matter what, exception or clean exit, like C#'s `finally`.

Custom exceptions are just subclasses of `Exception`:

```python
class BadRowError(Exception):
    """Raised when a CSV row cannot be parsed."""
```

When you catch one error and want to raise a different one *while preserving the original cause* — important for debugging — use `raise X from Y`:

```python
try:
    score = int(row["score"])
except ValueError as e:
    raise BadRowError(f"row {i}: {row}") from e
```

That `from e` causes the traceback to show *both* exceptions ("the above exception was the direct cause of the following"), which is invaluable in a server log. Equivalent to C#'s `throw new MyException(msg, innerException)`.

The one practical fact for today: catch the narrowest exception class you actually expect; chain with `from` so the root cause survives in tracebacks; use `else` for post-success code, `finally` for cleanup.

*Reference: <https://docs.python.org/3/tutorial/errors.html>*

### Context Managers and `with`

A *context manager* is an object that knows how to set something up on entry and tear it down on exit, even if an exception fires. The `with` statement is the syntax. The most common case is opening a file:

```python
from pathlib import Path

with open(Path("data/scores.csv"), encoding="utf-8") as f:
    text = f.read()
# file is guaranteed closed here, even if read() raised
```

This is the equivalent of C#'s `using` block. Without `with`, you must remember to call `.close()` in a `finally`; with `with`, the `__enter__` method opens and `__exit__` runs on the way out, exception or not. Most things that own a resource are context managers in the standard library: file handles, sockets, database connections, locks, `tempfile.TemporaryDirectory()`, and `httpx.AsyncClient`.

You can stack multiple in one statement:

```python
with open("in.csv") as src, open("out.json", "w") as dst:
    dst.write(transform(src.read()))
```

You will write your own context managers eventually (with `contextlib.contextmanager` or the `__enter__`/`__exit__` protocol), but for today the rule is just: *if a thing has a `close()` or `release()`, open it inside `with`.*

The one practical fact for today: every time you open a file, network connection, or DB session, do it inside a `with` block — leaks otherwise.

*Reference: <https://docs.python.org/3/reference/compound_stmts.html#with>*

### `pathlib`, `json`, and `csv`

The standard library covers all three.

**`pathlib.Path`** is the modern, object-oriented filesystem API. Treat a path as an object with methods, not a string you concatenate. It replaces messy `os.path.join` calls with `/` operator overloading:

```python
from pathlib import Path

data_dir = Path("data")
csv = data_dir / "scores.csv"          # data/scores.csv on Unix, data\scores.csv on Windows
csv.exists()                            # bool
csv.read_text(encoding="utf-8")         # one-shot read
out = data_dir / "summary.json"
out.parent.mkdir(parents=True, exist_ok=True)   # create missing parents, no error if exists
out.write_text("{}", encoding="utf-8")
```

**`json`** serialises Python dicts/lists to JSON and parses JSON back. Use `json.dumps(obj, indent=2)` for human-readable output, `json.loads(text)` to parse:

```python
import json
text = json.dumps({"alice": 100, "bob": 250}, indent=2)
data = json.loads(text)                 # back to dict
```

**`csv`** reads and writes comma-separated rows. The `DictReader` form yields each row as a dict keyed by the header row, which is almost always what you want:

```python
import csv

with open("scores.csv", encoding="utf-8", newline="") as f:
    reader = csv.DictReader(f)          # uses first row as field names
    for row in reader:
        print(row["player"], row["score"])
```

Note `newline=""` when opening a CSV — it tells Python to leave line-end translation to the `csv` module, otherwise you get blank rows on Windows.

The one practical fact for today: `Path` for paths, `json.dumps(..., indent=2)` for pretty JSON, `csv.DictReader` with `newline=""` for reading.

*Reference: <https://docs.python.org/3/library/pathlib.html>, <https://docs.python.org/3/library/json.html>, <https://docs.python.org/3/library/csv.html>*

## Best Practices

> Senior staff voice. Compressed judgment on how we usually run iteration, IO, and error handling in real backend services — not a second teaching pass on the theory above.

- **`pathlib.Path` everywhere; `os.path` only when you're touching legacy code.** `Path("data") / "scores.csv"` reads as filesystem; `os.path.join("data", "scores.csv")` reads as plumbing. The cross-platform-safe `/` operator alone earns the migration.
- **Every resource (file, socket, DB session, lock) opens inside a `with` block — no exceptions.** A bare `open()` that you remember to close 99% of the time leaks file descriptors the 1% an exception fires. `with` is one extra word and eliminates the entire class of leak.
- **Catch the narrowest exception you actually expect, chain with `raise ... from e`, and never bare-`except:`.** `except Exception` catches `KeyboardInterrupt` on some Python versions; `except:` catches *everything* including `SystemExit`. Both swallow bugs. Narrow `except` + `raise SpecificError from e` keeps tracebacks honest.
- **CSV reads use `csv.DictReader` with `newline=""` always.** The empty-string newline is non-negotiable on Windows — without it you get blank rows in every other position. `DictReader` over `reader` because you almost always want named access, not positional.
- **Generator expressions over list comprehensions when you only iterate once.** `sum(n*n for n in big)` never materialises the list; `sum([n*n for n in big])` allocates the full intermediate. For batches of thousands the difference is invisible; for batches of millions it's the difference between a snappy endpoint and an OOM.

## Exercises

### 1. Reproduce — Read and filter
- **Task:** Given `data/scores.csv` with columns `player,score`, write `summarize_scores(path: Path, min_score: int) -> dict[str, int]` returning `{player: max_score}` for entries above threshold.
- **Definition of Done:** Function returns expected dict for a fixture CSV.
- **Acceptance Criteria:**
  - [ ] Uses a `with` block to open the file.
  - [ ] Uses a comprehension somewhere in the implementation.
  - [ ] Raises a custom `BadRowError` (your own subclass of `Exception`) on a non-integer score, chained from `ValueError`.

### 2. Reapply — Write summary JSON
- **Task:** Add `write_summary(path: Path, summary: dict[str, int]) -> None` that dumps JSON. Round-trip test: read CSV, write JSON, read JSON back, assert equality.
- **Definition of Done:** Round-trip test passes.
- **Acceptance Criteria:**
  - [ ] JSON file is human-readable (indent=2).
  - [ ] Path is created if parent dir missing.
  - [ ] Test uses `tmp_path` pytest fixture.

## Self-Check

- Hand-edit one row to be invalid; rerun. Your custom exception should fire with a clear message naming the row.
