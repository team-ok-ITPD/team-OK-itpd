# [Backend Dev] Project validation shared by import, generation and author saves
from pathlib import PurePosixPath
import ast
import re

HIDDEN_ROOT = "__verification__"


class ProjectError(ValueError):
    pass


def validate_project(files, entry_file, *, allow_hidden=False):
    if not isinstance(files, dict) or not 1 <= len(files) <= 100:
        raise ProjectError("A project must contain between 1 and 100 text files.")
    total = 0
    for name, content in files.items():
        if not isinstance(name, str) or not isinstance(content, str):
            raise ProjectError("Project paths and file contents must be text.")
        path = PurePosixPath(name)
        if (
            not name or len(name) > 255 or str(path) != name
            or path.is_absolute() or ".." in path.parts or "\\" in name or ":" in name
            or any(part in (".git", ".debug-gym", ".env", "node_modules", "__pycache__") for part in path.parts)
            or (not allow_hidden and HIDDEN_ROOT in path.parts)
        ):
            raise ProjectError("Use regular relative project paths without secrets or generated files.")
        total += len(content.encode("utf-8"))
    if total > 5_000_000:
        raise ProjectError("The project exceeds 5 MB.")
    if entry_file not in files:
        raise ProjectError("The source entry file is missing from the project.")
    return files


def entry_path(bug):
    if bug.entry_file:
        return bug.entry_file
    matches = [name for name, source in bug.project_files.items() if source == bug.buggy_code]
    return matches[0] if matches else "main.py"


def project_files(bug):
    files = dict(bug.project_files or {entry_path(bug): bug.buggy_code})
    if bug.tests_code and not any(
        name.endswith(".py") and PurePosixPath(name).name.startswith("test_")
        for name in files
    ):
        files["test_main.py"] = bug.tests_code
    return files


def python_test_files(files):
    return [
        name for name in files
        if name.endswith(".py") and PurePosixPath(name).name.startswith("test_")
    ]


def is_test_file(name):
    file = PurePosixPath(name).name
    return (file.startswith("test_") and file.endswith(".py")) or file.endswith((".test.js", ".test.mjs", ".test.cjs"))


def validate_hidden_tests(files, language=None):
    if not isinstance(files, dict):
        raise ProjectError("Hidden tests must be a map of file paths to UTF-8 test source.")
    if not files:
        return files
    if any(not isinstance(name, str) or not is_test_file(name) for name in files):
        raise ProjectError("Hidden archives may contain only test_*.py or *.test.js/mjs/cjs files.")
    if language in ("python", "python3", "python 3") and any(not name.endswith(".py") for name in files):
        raise ProjectError("Python exercises require Python hidden tests.")
    if language == "javascript" and any(not name.endswith((".test.js", ".test.mjs", ".test.cjs")) for name in files):
        raise ProjectError("JavaScript exercises require JavaScript hidden tests.")
    validate_project({"__source__.txt": "", **files}, "__source__.txt")
    return files


def verification_files(bug):
    files = project_files(bug)
    validate_hidden_tests(bug.hidden_tests, bug.language.lower())
    public_text = "\n".join(files.values()) + "\n" + bug.description
    if any(source.strip() and source.strip() in public_text for source in bug.hidden_tests.values()):
        raise ProjectError("A hidden test file duplicates content in the visible project. Keep the two suites separate.")
    files.update({f"{HIDDEN_ROOT}/{name}": source for name, source in bug.hidden_tests.items()})
    validate_project(files, entry_path(bug), allow_hidden=True)
    return files


def split_author_files(files, entry, language=None):
    hidden = {name[len(HIDDEN_ROOT)+1:]: value for name, value in files.items() if name.startswith(HIDDEN_ROOT+"/")}
    visible = {name: value for name, value in files.items() if not name.startswith(HIDDEN_ROOT+"/")}
    validate_project(visible, entry)
    validate_hidden_tests(hidden, language)
    return visible, hidden


def test_function_count(files):
    count = 0
    for name, source in files.items():
        if name.endswith(".py"):
            try:
                tree = ast.parse(source)
            except SyntaxError:
                continue
            count += sum(isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test_") for node in ast.walk(tree))
        else:
            count += len(re.findall(r"\b(?:test|it)\s*\(", source))
    return count
