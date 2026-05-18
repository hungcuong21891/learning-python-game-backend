# Day 03 — Classes, Dataclasses, Type Hints

> Plan index: [plan.md](../plan.md) · Tracker: [tracker.md](../tracker.md)
> Previous: [Day 02 — Functions, Modules, Packages](./day-02-functions-modules.md) · Next: [Day 04 — Iterables, Comprehensions, Exceptions, File I/O](./day-04-iterables-exceptions-io.md)

**Phase:** 1 — Python Foundations

**Measurable goal:** Model a `Player` and `Score` with dataclasses, add a method, and write tests verifying immutability of frozen dataclasses.

## Background Theory

> Read this section through end-to-end. It is written to teach the concept, not to point you at a source. References at the end of each section are optional further reading — you should NOT need to open them to do today's exercises.

### Python Classes vs C# Classes

A Python class declares a *type* whose instances hold attributes set by an `__init__` method. The shape of an instance is not fixed at compile time — you can add attributes after construction, and there is no compiler that knows in advance what fields exist. Coming from C#, picture a class where every field is implicitly `public`, every method virtual, and there is no compile-time visibility check.

```python
class Player:
    def __init__(self, name: str, level: int):
        self.name = name        # 'self' is C#'s 'this' — explicit first parameter
        self.level = level

    def level_up(self) -> None:
        self.level += 1

p = Player("Hùng", 5)
p.level_up()
p.title = "Hero"   # legal — attribute added on the fly
```

There are no `public` / `private` / `protected` keywords. The convention is:
- `name` — public.
- `_name` — single leading underscore: "internal, please don't touch from outside this module".
- `__name` — double leading underscore: triggers *name mangling* (it becomes `_ClassName__name`), used to avoid accidental subclass clashes. Not the same as private — anyone determined enough still reaches it.

`self` is the explicit first parameter on every instance method (it's not implicit like C#'s `this`). Class-level constructors — what would be `static` in C# — are written as separate `@classmethod` or `@staticmethod` methods, but you'll mostly use plain `__init__` and dataclasses for now.

The one practical fact for today: visibility is by convention only; `self` is explicit; instances are open bags of attributes.

*Reference: <https://docs.python.org/3/tutorial/classes.html>*

### `@dataclass` and `@dataclass(frozen=True)`

Writing `__init__`, `__repr__`, and `__eq__` for every value-holding class gets old fast. The `dataclasses` module fixes this with a class decorator that synthesises those methods from the type-annotated fields you declare. It is roughly Python's answer to C# records.

```python
from dataclasses import dataclass
from datetime import datetime

@dataclass
class Player:
    name: str
    level: int = 1            # defaults work as you'd expect

@dataclass(frozen=True)
class Score:
    player_name: str
    value: int
    submitted_at: datetime
```

The decorator generates `__init__(self, name, level=1)`, a sensible `__repr__` (`Player(name='Hùng', level=5)`), and an `__eq__` that compares field-by-field. With `frozen=True`, it additionally makes instances *immutable* — assigning to a field after construction raises `FrozenInstanceError`. That is how you get C#-record-like value semantics: equality by fields, no mutation. Frozen dataclasses are also hashable, so they can be dict keys or set members.

Dataclasses are the right default whenever the class exists primarily to carry data. Use plain classes when you need rich custom logic in `__init__` or method-heavy behaviour.

The one practical fact for today: `@dataclass` for mutable records, `@dataclass(frozen=True)` for immutable value objects that need equality and hashing.

*Reference: <https://docs.python.org/3/library/dataclasses.html>*

### Type Hints in Depth

You met type hints on Day 01 — they're optional annotations Python ignores at runtime by default but that mypy/pyright/your IDE use for static checking. Today you need the richer vocabulary you'll see in FastAPI and Pydantic code:

```python
from typing import Literal, Protocol

scores: list[int] = [100, 90, 85]                # generic container, 3.9+ syntax
players: dict[str, int] = {"hung": 5}            # key→value
maybe_winner: str | None = None                  # union, 3.10+ — replaces Optional[str]
status: Literal["pending", "ok", "failed"] = "pending"   # restricted set of string values
```

Things to know:
- `list[int]` and `dict[str, int]` are the modern generic-container forms. Older code uses `List[int]` from `typing`; both still work.
- `int | None` is the same as `Optional[int]` — both spell "either int or None". Prefer the pipe form on 3.10+.
- `Union[A, B, C]` and `A | B | C` are equivalent.
- `Literal["a", "b"]` constrains a value to one of a fixed set of literal constants. Pydantic uses this heavily for status fields and enums.
- Type hints on fields, parameters, and return values are *not* enforced at runtime — they only get checked when you run a type checker. Pydantic and FastAPI are notable exceptions: they actually validate against the hints at runtime.

The one practical fact for today: prefer `list[int]`, `dict[str, int]`, `int | None`, and `Literal[...]` when modelling data; they read cleanly and your IDE will catch mismatches.

*Reference: <https://docs.python.org/3/library/typing.html>*

### `Protocol` and Structural Typing

C# interfaces are *nominal* — a class implements `IDisposable` only if it explicitly says `: IDisposable`. Python's `typing.Protocol` is the *structural* counterpart, often called duck typing made formal: any class that has the right methods and signatures *is* the protocol, no inheritance declaration required. This is the same idea as TypeScript interfaces or Go interfaces.

```python
from typing import Protocol

class Scorer(Protocol):
    def compute(self, player: Player) -> int: ...

class KillsScorer:                            # NOTE: no inheritance from Scorer
    def compute(self, player: Player) -> int:
        return player.level * 10

class TimeScorer:
    def compute(self, player: Player) -> int:
        return player.level * 5

def total(scorers: list[Scorer], p: Player) -> int:
    return sum(s.compute(p) for s in scorers)
```

`KillsScorer` and `TimeScorer` satisfy `Scorer` purely because they have a `compute` method with the right signature. No `: Scorer` declaration, no abstract base class, no registration. mypy/pyright will validate that any value passed where a `Scorer` is expected has the required shape.

When do you reach for `Protocol`? When you want a type-checked seam without forcing existing classes (often from a library you don't own) to inherit from yours. It's the cleanest Python equivalent of "depend on an interface, not a concrete class" — minus the rigidity of nominal interfaces.

The one practical fact for today: define a `Protocol` to type a contract; any class whose methods match satisfies it without needing to inherit.

*Reference: <https://docs.python.org/3/library/typing.html#typing.Protocol>*

## Best Practices

> Senior staff voice. Compressed judgment on how we usually model data and contracts in real backend services — not a second teaching pass on the theory above.

- **Default to `@dataclass` for any class that primarily carries fields; use `frozen=True` whenever you don't have a reason to mutate.** Frozen instances are hashable, thread-safer, and refuse silent state corruption — that's worth the one extra keyword. Reach for plain classes only when behaviour dominates over data.
- **Mutable default fields go through `field(default_factory=list)`, not `= []`.** The same "evaluate-once" trap from regular function defaults applies inside dataclasses, and dataclass *also* errors if you try `= []` — `default_factory` is both the workaround and the convention. Memorize the import.
- **Use `Protocol` for testing seams, not for "interface" everywhere.** Defining a `Protocol` for every collaborator just to recreate Java is overkill in Python — the duck typing usually does the job. Reach for `Protocol` when you have *more than one* concrete implementation OR when you want a fake in tests with type-checker support.
- **Avoid double-underscore (`__`) name mangling unless you're writing a library base class.** Name mangling solves one rare problem (subclass attribute collision) and creates a different one (every reader needs to know the rule). Single leading underscore communicates "internal" just fine and stays grep-friendly.
- **Type hints on every dataclass field — never bare `value = 0`.** A dataclass without annotations on a field silently treats that field as a class variable, not an instance field. The bug is invisible until two instances share state — discipline yourself to annotate every line.

## Exercises

### 1. Reproduce — Player and Score dataclasses
- **Task:** In `gameutil/models.py`, define `Player(name: str, level: int)` and `Score(player_name: str, value: int, submitted_at: datetime)`. Make `Score` frozen.
- **Definition of Done:** Module imports cleanly; instances of both can be created.
- **Acceptance Criteria:**
  - [ ] Test creates a `Score` and asserts `setattr` raises `FrozenInstanceError`.
  - [ ] `Player` has a method `level_up()` that increments level by 1.
  - [ ] All fields have type hints.

### 2. Reapply — Protocol-based scorer
- **Task:** Define `Protocol` `Scorer` with method `compute(player: Player) -> int`. Implement two concrete scorers (`KillsScorer`, `TimeScorer`). Write a function that takes any `Scorer`.
- **Definition of Done:** Function dispatches correctly to either implementation.
- **Acceptance Criteria:**
  - [ ] Function signature uses `Scorer` protocol type.
  - [ ] Neither concrete class inherits from `Scorer` (structural typing demonstrated).
  - [ ] Tests cover both implementations.

## Self-Check

- Run `mypy gameutil/` (install mypy first). Fix any type errors. Type errors prove your hints are working.
