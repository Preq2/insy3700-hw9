"""Shim for Gradescope-style autograders.

Some autograders copy the uploaded file to `submission.py` and then run
`import submission`.  This module exists so that if the whole repository is
uploaded instead of the single file, `import submission` still resolves and
`submission.silverMeal(...)` works.

The actual assignment file is hw9silverMeal.py - submit that one on its own.
"""

from hw9silverMeal import silverMeal  # noqa: F401

__all__ = ["silverMeal"]
