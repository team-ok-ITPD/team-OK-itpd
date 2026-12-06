# [Backend Dev] Real isolated verification in the built IDE image (opt-in: needs Docker)
"""Run submissions through core.runtime.verify in a real container.

Skipped unless DEBUG_GYM_DOCKER_TESTS=1, because it needs Docker and the
`debug-gym-v2-ide` image (or DEBUG_GYM_IDE_IMAGE). Product checks CI enables it
after building app/v2/ide. Locally:

    docker build -t debug-gym-v2-ide app/v2/ide
    DEBUG_GYM_DOCKER_TESTS=1 python manage.py test core.test_runtime_docker
"""
import os
import unittest

from django.test import SimpleTestCase

from . import runtime
from .models import Bug

PY_BUGGY = "def average(xs):\n    return sum(xs) / len(xs)\n"
PY_FIXED = "def average(xs):\n    return sum(xs) / len(xs) if xs else 0\n"
PY_VISIBLE = (
    "from main import average\n\n"
    "def test_basic():\n    assert average([2, 4]) == 3\n\n"
    "def test_empty():\n    assert average([]) == 0\n"
)
PY_HIDDEN = (
    "from main import average\n\n"
    "def test_one():\n    assert average([5]) == 5\n\n"
    "def test_empty_hidden():\n    assert average([]) == 0\n\n"
    "def test_negative():\n    assert average([-1, 1]) == 0\n"
)

JS_BUGGY = "function add(a, b) { return a - b; }\nmodule.exports = { add };\n"
JS_FIXED = "function add(a, b) { return a + b; }\nmodule.exports = { add };\n"
JS_VISIBLE = (
    "const test = require('node:test');\nconst assert = require('node:assert');\n"
    "const { add } = require('./main.js');\n"
    "test('adds', () => assert.strictEqual(add(2, 3), 5));\n"
)
JS_HIDDEN = (
    "const test = require('node:test');\nconst assert = require('node:assert');\n"
    "const { add } = require('../main.js');\n"
    "test('zero', () => assert.strictEqual(add(0, 0), 0));\n"
    "test('negative', () => assert.strictEqual(add(-2, 1), -1));\n"
)

# Passes only when the submission cannot reach the network.
NETWORK_PROBE = (
    "import socket\n\n"
    "def reach():\n"
    "    try:\n"
    "        socket.create_connection(('1.1.1.1', 53), timeout=2).close()\n"
    "        return True\n"
    "    except OSError:\n"
    "        return False\n"
)
NETWORK_TEST = "from main import reach\n\ndef test_network_is_blocked():\n    assert reach() is False\n"


def make_bug(language, code, entry, visible_name, visible, hidden=None):
    return Bug(
        title="Docker check", description="Runtime check", buggy_code=code,
        language=language, entry_file=entry,
        project_files={entry: code, visible_name: visible}, hidden_tests=hidden or {},
    )


@unittest.skipUnless(os.environ.get("DEBUG_GYM_DOCKER_TESTS") == "1", "set DEBUG_GYM_DOCKER_TESTS=1 to run with Docker")
class RealVerificationTests(SimpleTestCase):
    def test_python_counts_visible_and_hidden_tests(self):
        bug = make_bug("python", PY_BUGGY, "main.py", "test_main.py", PY_VISIBLE, {"test_hidden.py": PY_HIDDEN})
        self.assertEqual(runtime.verify(bug, PY_BUGGY), (3, 5))
        self.assertEqual(runtime.verify(bug, PY_FIXED), (5, 5))

    def test_javascript_counts_visible_and_hidden_tests(self):
        bug = make_bug("javascript", JS_BUGGY, "main.js", "main.test.js", JS_VISIBLE, {"hidden.test.js": JS_HIDDEN})
        self.assertEqual(runtime.verify(bug, JS_BUGGY), (1, 3))
        self.assertEqual(runtime.verify(bug, JS_FIXED), (3, 3))

    def test_submission_has_no_network(self):
        bug = make_bug("python", NETWORK_PROBE, "main.py", "test_main.py", NETWORK_TEST)
        self.assertEqual(runtime.verify(bug, NETWORK_PROBE), (1, 1))
