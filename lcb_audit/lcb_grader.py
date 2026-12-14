"""Windows-safe faithful port of LiveCodeBench's official testing_util.py grader
plus clean subprocess grader to separate harness bugs from dataset bugs."""
from __future__ import annotations

import ast
import json
import multiprocessing
import queue
import sys
import time
import traceback
from decimal import Decimal
from io import StringIO
from types import ModuleType
from unittest.mock import mock_open, patch

# Exact import_string copied verbatim from LiveCodeBench/lcb_runner/evaluation/testing_util.py (commit 28fef95)
LCB_IMPORT_STRING = (
    "from string import *\nfrom re import *\nfrom datetime import *\nfrom collections import *\n"
    "from heapq import *\nfrom bisect import *\nfrom copy import *\nfrom math import *\n"
    "from random import *\nfrom statistics import *\nfrom itertools import *\nfrom functools import *\n"
    "from operator import *\nfrom io import *\nfrom sys import *\nfrom json import *\n"
    "from builtins import *\nfrom typing import *\nimport string\nimport re\nimport datetime\n"
    "import collections\nimport heapq\nimport bisect\nimport copy\nimport math\nimport random\n"
    "import statistics\nimport itertools\nimport functools\nimport operator\nimport io\n"
    "import sys\nimport json\nsys.setrecursionlimit(50000)\n"
)


class MockBuffer:
    """Exact copy of LiveCodeBench testing_util.MockBuffer (preserves its readline() bug)."""
    def __init__(self, inputs: str):
        self.inputs = inputs.encode("utf-8")

    def read(self, *args):
        return self.inputs

    def readline(self, *args):
        return self.inputs.split(b"\n")[0] + b"\n"


class MockStdinWithBuffer:
    """Exact copy of LiveCodeBench testing_util.MockStdinWithBuffer."""
    def __init__(self, inputs: str):
        self.inputs = inputs
        self._stringio = StringIO(inputs)
        self.buffer = MockBuffer(inputs)

    def read(self, *args):
        return self.inputs

    def readline(self, *args):
        return self._stringio.readline(*args)

    def readlines(self, *args):
        return self.inputs.split("\n")

    def __getattr__(self, name):
        return getattr(self._stringio, name)


class Capturing(list):
    def __enter__(self):
        self._stdout = sys.stdout
        sys.stdout = self._stringio = StringIO()
        self._stringio.close = lambda x: 1
        return self

    def __exit__(self, *args):
        self.append(self._stringio.getvalue())
        del self._stringio
        sys.stdout = self._stdout


def clean_if_name(code: str) -> str:
    try:
        astree = ast.parse(code)
        last_block = astree.body[-1]
        if isinstance(last_block, ast.If):
            condition = last_block.test
            if ast.unparse(condition).strip() == "__name__ == '__main__'":
                code = ast.unparse(astree.body[:-1]) + "\n" + ast.unparse(last_block.body)
    except Exception:
        pass
    return code


def make_function(code: str) -> str:
    try:
        import_stmts = []
        all_other_stmts = []
        astree = ast.parse(code)
        for stmt in astree.body:
            if isinstance(stmt, (ast.Import, ast.ImportFrom)):
                import_stmts.append(stmt)
            else:
                all_other_stmts.append(stmt)
        function_ast = ast.FunctionDef(
            name="wrapped_function",
            args=ast.arguments(posonlyargs=[], args=[], kwonlyargs=[], kw_defaults=[], defaults=[]),
            body=all_other_stmts,
            decorator_list=[],
            lineno=-1,
        )
        return LCB_IMPORT_STRING + "\n" + ast.unparse(import_stmts) + "\n" + ast.unparse(function_ast)
    except Exception:
        return code


def convert_line_to_decimals(line: str) -> tuple[bool, list[Decimal]]:
    try:
        return True, [Decimal(elem) for elem in line.split()]
    except Exception:
        return False, []


def get_stripped_lines(val: str) -> list[str]:
    val = val.strip()
    return [ln.strip() for ln in val.split("\n")]


def _worker_grade(payload: dict, out_q: multiprocessing.Queue):
    """Run grading inside an isolated child process."""
    try:
        # Mirror LiveCodeBench's compute_code_generation_metrics.py line 7 (50000 digits)
        int_digits = payload.get("int_max_str_digits", 50000)
        if int_digits is not None:
            sys.set_int_max_str_digits(int_digits)

        code = payload["code"]
        all_inputs = payload["inputs"]
        all_outputs = payload["outputs"]
        fn_name = payload["fn_name"]
        mode = payload.get("mode", "lcb_exact")  # "lcb_exact" or "float_tol"

        if fn_name is not None:
            full_code = LCB_IMPORT_STRING + "\n\n" + code
            tmp_sol = ModuleType("tmp_sol", "")
            exec(full_code, tmp_sol.__dict__)
            compiled_sol = tmp_sol.Solution() if "class Solution" in full_code else tmp_sol
            method = getattr(compiled_sol, fn_name)
            parsed_inputs = [[json.loads(line) for line in inp.split("\n")] for inp in all_inputs]
            parsed_outputs = [json.loads(out) for out in all_outputs]

            for idx, (gt_inp, gt_out) in enumerate(zip(parsed_inputs, parsed_outputs)):
                pred = method(*gt_inp)
                if isinstance(pred, tuple):
                    pred = list(pred)
                if pred != gt_out:
                    out_q.put({
                        "passed": False,
                        "failed_idx": idx,
                        "error_code": -2,
                        "error_message": "Wrong Answer",
                        "output": repr(pred)[:200],
                        "expected": repr(gt_out)[:200],
                        "input": repr(gt_inp)[:200],
                    })
                    return
            out_q.put({"passed": True, "n_tests": len(all_inputs)})
        else:
            wrapped = make_function(clean_if_name(code))
            tmp_sol = ModuleType("tmp_sol", "")
            exec(wrapped, tmp_sol.__dict__)
            method = getattr(tmp_sol, "wrapped_function")

            for idx, (gt_inp, gt_out) in enumerate(zip(all_inputs, all_outputs)):
                inputs_line_iterator = iter(gt_inp.split("\n"))
                mock_stdin = MockStdinWithBuffer(gt_inp)
                with Capturing() as captured:
                    with (
                        patch("builtins.open", mock_open(read_data=gt_inp)),
                        patch("sys.stdin", mock_stdin),
                        patch("sys.stdin.readline", lambda *args: next(inputs_line_iterator)),
                        patch("sys.stdin.readlines", lambda *args: gt_inp.split("\n")),
                        patch("sys.stdin.read", lambda *args: gt_inp),
                    ):
                        try:
                            method()
                        except SystemExit:
                            pass
                pred = captured[0]
                p_lines = get_stripped_lines(pred)
                g_lines = get_stripped_lines(gt_out)
                if len(p_lines) != len(g_lines):
                    out_q.put({
                        "passed": False,
                        "failed_idx": idx,
                        "error_code": -2,
                        "error_message": "Wrong answer: mismatched output length",
                        "output": pred[:200],
                        "expected": gt_out[:200],
                        "input": gt_inp[:200],
                    })
                    return
                for li, (pl, gl) in enumerate(zip(p_lines, g_lines)):
                    if pl == gl:
                        continue
                    ok1, dp = convert_line_to_decimals(pl)
                    ok2, dg = convert_line_to_decimals(gl)
                    if ok1 and ok2 and dp == dg:
                        continue
                    out_q.put({
                        "passed": False,
                        "failed_idx": idx,
                        "error_code": -2,
                        "error_message": f"Wrong answer at line {li}: {pl[:80]} != {gl[:80]}",
                        "output": pred[:200],
                        "expected": gt_out[:200],
                        "input": gt_inp[:200],
                    })
                    return
            out_q.put({"passed": True, "n_tests": len(all_inputs)})
    except Exception as e:
        out_q.put({
            "passed": False,
            "error_code": -4,
            "error_message": f"{type(e).__name__}: {e}",
            "traceback": traceback.format_exc()[-400:],
        })


def grade_solution(
    code: str,
    inputs: list[str],
    outputs: list[str],
    fn_name: str | None,
    timeout: float = 8.0,
    int_max_str_digits: int | None = 50000,
    io_file: str | None = None,
) -> dict:
    """Grade code against (inputs, outputs) with faithful LiveCodeBench semantics and hard process timeout."""
    import os
    import subprocess
    import tempfile

    t0 = time.perf_counter()
    with tempfile.TemporaryDirectory() as td:
        meta_p = os.path.join(td, "meta.json")
        out_p = os.path.join(td, "out.json")
        if io_file is None:
            io_p = os.path.join(td, "io.json")
            with open(io_p, "w", encoding="utf-8") as f:
                json.dump({"inputs": inputs, "outputs": outputs}, f)
        else:
            io_p = io_file
        with open(meta_p, "w", encoding="utf-8") as f:
            json.dump({"code": code, "fn_name": fn_name, "int_max_str_digits": int_max_str_digits, "io_file": io_p}, f)
        try:
            proc = subprocess.run(
                [sys.executable, __file__, meta_p, out_p],
                capture_output=True,
                text=True,
                timeout=timeout,
            )
            elapsed = round(time.perf_counter() - t0, 3)
            if os.path.exists(out_p):
                with open(out_p, "r", encoding="utf-8") as f:
                    res = json.load(f)
                res["elapsed_s"] = elapsed
                return res
            return {
                "passed": False,
                "error_code": -4,
                "error_message": f"Subprocess failed (exit={proc.returncode}): {proc.stderr[-200:]}",
                "elapsed_s": elapsed,
            }
        except subprocess.TimeoutExpired:
            elapsed = round(time.perf_counter() - t0, 3)
            return {"passed": False, "error_code": -3, "error_message": "Time Limit Exceeded", "elapsed_s": elapsed}


def _cli_entry():
    meta_p, out_p = sys.argv[1], sys.argv[2]
    with open(meta_p, "r", encoding="utf-8") as f:
        meta = json.load(f)
    with open(meta["io_file"], "r", encoding="utf-8") as f:
        io_data = json.load(f)
    payload = {
        "code": meta["code"],
        "inputs": io_data["inputs"],
        "outputs": io_data["outputs"],
        "fn_name": meta["fn_name"],
        "int_max_str_digits": meta["int_max_str_digits"],
    }

    class _DirectQ:
        def __init__(self):
            self.item = None
        def put(self, x):
            self.item = x

    dq = _DirectQ()
    _worker_grade(payload, dq)
    with open(out_p, "w", encoding="utf-8") as f:
        json.dump(dq.item, f)


if __name__ == "__main__":
    _cli_entry()
