# Repository Guidelines

## Project Structure

- `main.py` contains a small student grade management program. It stores student records in memory as dictionaries with `name` and `score` fields. The `main()` function demonstrates the operations and prints results in Chinese.
- `test_main.py` contains the unit tests for the grade management functions.
- `notebook/` contains study notes. Put note updates there, following the existing numbered filenames such as `notebook/1.git`.

## Run and Test

Run these commands from the repository root. The project uses the Python 3 standard library and requires no build step.

- `python3 -B main.py` runs the demo. Use it to check changes to console output.
- `python3 -B -m unittest -v` discovers and runs the unit tests.
- `python3 -B -m unittest -v test_main.FindStudentTests` runs only the student lookup tests.

## Coding Style

Use four spaces for indentation and `snake_case` for functions and variables, as in `find_student`. Keep calculations and lookups in functions that return values, with demo output in `main()` or its display helpers. Retain the `if __name__ == "__main__"` guard so tests can import the module without running the demo.

## Testing Guidelines

Use `unittest.TestCase` and descriptive `test_*` method names. Use `unittest.mock.patch.object` to replace `main.students` with a fresh list when testing functions that depend on student data. Cover the behavior you change and relevant edge cases, such as duplicate names for lookup or tied scores for ranking. Run the full suite before opening a pull request.

## Commits and Pull Requests

Write a short commit subject that identifies the change. Recent history includes descriptive Chinese subjects and the `feat:` prefix for the initial implementation. In a pull request, summarize the behavior or notes changed, report the tests you ran, and link a related issue when one exists. Include sample console output when it helps reviewers verify a visible change.
