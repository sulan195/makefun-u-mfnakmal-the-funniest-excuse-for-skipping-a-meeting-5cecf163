"""Tests for the meeting-excuse entry program (main.py).

Covers the competition gate (1-200 chars, UTF-8, non-whitespace,
single line) plus determinism and exact output bytes.
"""

import os
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import main


def test_line_length_and_content():
    assert 1 <= len(main.LINE) <= 200, len(main.LINE)
    assert main.LINE.strip() != ""
    assert "\n" not in main.LINE and "\r" not in main.LINE
    main.validate(main.LINE)


def test_validate_rejects_too_long():
    try:
        main.validate("x" * 201)
    except ValueError:
        return
    raise AssertionError("201-char line was not rejected")


def test_validate_rejects_whitespace_only():
    try:
        main.validate("   ")
    except ValueError:
        return
    raise AssertionError("whitespace-only line was not rejected")


def test_validate_rejects_newline():
    try:
        main.validate("two\nlines")
    except ValueError:
        return
    raise AssertionError("multi-line text was not rejected")


def test_validate_rejects_empty():
    try:
        main.validate("")
    except ValueError:
        return
    raise AssertionError("empty line was not rejected")


def test_main_writes_exact_bytes():
    with tempfile.TemporaryDirectory() as tmp:
        env = dict(os.environ, MAKEFUN_OUTPUT_DIR=tmp)
        proc = subprocess.run(
            [sys.executable, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "main.py")],
            env=env, capture_output=True, text=True, timeout=30,
        )
        assert proc.returncode == 0, proc.stderr
        with open(os.path.join(tmp, "entry.txt"), "rb") as handle:
            data = handle.read()
        assert data == main.LINE.encode("utf-8")
        assert not data.endswith(b"\n")


def test_determinism_two_runs_same_bytes():
    with tempfile.TemporaryDirectory() as tmp:
        env = dict(os.environ, MAKEFUN_OUTPUT_DIR=tmp)
        outs = []
        for _ in range(2):
            proc = subprocess.run(
                [sys.executable, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "main.py")],
                env=env, capture_output=True, text=True, timeout=30,
            )
            assert proc.returncode == 0, proc.stderr
            with open(os.path.join(tmp, "entry.txt"), "rb") as handle:
                outs.append(handle.read())
        assert outs[0] == outs[1] == main.LINE.encode("utf-8")
