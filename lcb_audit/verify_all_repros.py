"""Run the retained 16-case, 10-problem reproduction script against owner-supplied inputs.
This is not executable coverage for all 47 published audit claims."""
from __future__ import annotations

import base64
import json
import pickle
import sys
import zlib
import os
from pathlib import Path

ROOT = Path(os.environ.get("LCB_AUDIT_ROOT") or Path(__file__).resolve().parent.parent)

sys.set_int_max_str_digits(250000)

from .lcb_grader import grade_solution

CGL = ROOT / "work_cache" / "datasets" / "code_generation_lite"
OUT = Path(os.environ.get("LCB_REPRO_OUTPUT") or "reproduction-output")


def load_prob(target_qids: set[str]) -> dict[str, dict]:
    out = {}
    for fn in ["test.jsonl", "test2.jsonl", "test3.jsonl", "test4.jsonl", "test5.jsonl", "test6.jsonl"]:
        with open(CGL / fn, "r", encoding="utf-8") as f:
            for line in f:
                obj = json.loads(line)
                qid = str(obj["question_id"])
                if qid in target_qids:
                    pub = json.loads(obj["public_test_cases"])
                    try:
                        priv = json.loads(obj["private_test_cases"])
                    except Exception:
                        priv = json.loads(pickle.loads(zlib.decompress(base64.b64decode(obj["private_test_cases"].encode()))))
                    all_t = pub + priv
                    out[qid] = {
                        "obj": obj,
                        "inputs": [t["input"] for t in all_t],
                        "outputs": [t["output"] for t in all_t],
                        "fn_name": json.loads(obj["metadata"]).get("func_name"),
                    }
    return out


def main():
    targets = {
        "abc375_b", "3613", "3763", "abc319_c", "abc379_e", "abc395_a",
        "1873_A", "3230", "3344", "3478", "2887", "3018", "3308",
        "abc355_e", "3234", "abc315_e", "abc363_f", "abc397_d",
    }
    missing = [str(CGL / name) for name in ('test.jsonl', 'test2.jsonl', 'test3.jsonl', 'test4.jsonl', 'test5.jsonl', 'test6.jsonl') if not (CGL / name).is_file()]
    if missing:
        raise SystemExit('Required owner-supplied pinned inputs absent. Set LCB_AUDIT_ROOT; see README.md. No result was verified.')
    probs = load_prob(targets)
    results = {}

    # 1. Float tolerance bug on EASY abc375_b (Traveling Takahashi Problem)
    code_375b = """import sys, math
data = sys.stdin.read().split()
n = int(data[0])
cx = cy = 0
ans = 0.0
idx = 1
for _ in range(n):
    x, y = int(data[idx]), int(data[idx+1])
    idx += 2
    ans += math.hypot(x - cx, y - cy)
    cx, cy = x, y
ans += math.hypot(cx, cy)
print(f"{ans:.12f}")
"""
    results["abc375_b_valid_float"] = grade_solution(code_375b, probs["abc375_b"]["inputs"], probs["abc375_b"]["outputs"], None, timeout=10.0)

    # 2. Float tolerance bug on LeetCode 3613 (maximize-amount-after-two-days-of-conversions)
    code_3613 = """class Solution:
    def maxAmount(self, initialCurrency: str, pairs1: List[List[str]], rates1: List[float], pairs2: List[List[str]], rates2: List[float]) -> float:
        def bellman(start_vals, pairs, rates):
            vals = dict(start_vals)
            for _ in range(len(pairs) + 1):
                for (u, v), r in zip(pairs, rates):
                    if u in vals and vals[u] * r > vals.get(v, 0.0):
                        vals[v] = vals[u] * r
                    if v in vals and vals[v] / r > vals.get(u, 0.0):
                        vals[u] = vals[v] / r
            return vals
        d1 = bellman({initialCurrency: 1.0}, pairs1, rates1)
        d2 = bellman(d1, pairs2, rates2)
        return d2[initialCurrency]
"""
    results["3613_valid_exact_float"] = grade_solution(code_3613, probs["3613"]["inputs"], probs["3613"]["outputs"], "maxAmount", timeout=10.0)
    # Prove that rounding to 5 decimals (an undocumented hack!) makes it PASS!
    code_3613_round5 = code_3613.replace("return d2[initialCurrency]", "return round(d2[initialCurrency], 5)")
    results["3613_hack_round5"] = grade_solution(code_3613_round5, probs["3613"]["inputs"], probs["3613"]["outputs"], "maxAmount", timeout=10.0)

    # 3. Float tolerance bug on LeetCode 3763 (separate-squares-i)
    code_3763 = """class Solution:
    def separateSquares(self, squares: List[List[int]]) -> float:
        total = sum(l * l for _, _, l in squares)
        lo = min(y for _, y, _ in squares)
        hi = max(y + l for _, y, l in squares)
        for _ in range(80):
            mid = (lo + hi) / 2.0
            below = 0.0
            for _, y, l in squares:
                if mid > y:
                    below += l * min(l, mid - y)
            if below * 2.0 >= total:
                hi = mid
            else:
                lo = mid
        return (lo + hi) / 2.0
"""
    results["3763_valid_exact_float"] = grade_solution(code_3763, probs["3763"]["inputs"], probs["3763"]["outputs"], "separateSquares", timeout=10.0)
    code_3763_round5 = code_3763.replace("return (lo + hi) / 2.0", "return round((lo + hi) / 2.0, 5)")
    results["3763_hack_round5"] = grade_solution(code_3763_round5, probs["3763"]["inputs"], probs["3763"]["outputs"], "separateSquares", timeout=10.0)

    # 4. Python 3.11 int_max_str_digits bug on abc379_e (Sum of All Substrings, 193,737-digit output!)
    code_379e = """import sys
data = sys.stdin.read().split()
n = int(data[0])
s = data[1]
# Exact sum of all substrings = sum_{i=0}^{n-1} int(s[i]) * (i+1) * (10^{n-i} - 1) // 9
# Using Horner in base 10 via exact Python integer arithmetic (O(N) via digit carries -> single int, then print(int))
# Wait: computing big int directly via carry array -> int(''.join(...)) or base-10^9 chunking -> int:
cur = 0
cols = []
for i, ch in enumerate(s):
    cur += (i + 1) * int(ch)
    cols.append(cur)
# Now build the exact integer in base 10 without string trick:
# Convert cols directly to Python int using divide-and-conquer / decimal string?
# Even simpler: simulate standard Python big-int approach:
# Wait: sum_{k=0}^{n-1} cols[k] * 10^{n-1-k}
def build_int(arr):
    # O(N log^2 N) divide-and-conquer exact int
    if len(arr) <= 64:
        v = 0
        for x in arr:
            v = v * 10 + x
        return v
    mid = len(arr) // 2
    right_len = len(arr) - mid
    return build_int(arr[:mid]) * (10 ** right_len) + build_int(arr[mid:])
ans = build_int(cols)
print(ans)
"""
    results["abc379_e_py311_lcb_50000_limit"] = grade_solution(code_379e, probs["abc379_e"]["inputs"], probs["abc379_e"]["outputs"], None, timeout=15.0, int_max_str_digits=50000)
    results["abc379_e_unlimited_digits"] = grade_solution(code_379e, probs["abc379_e"]["inputs"], probs["abc379_e"]["outputs"], None, timeout=15.0, int_max_str_digits=0)

    # 5. Case-insensitive promise broken by testing_util.py on abc395_a and 1873_A
    code_395a_upper = """import sys
data = list(map(int, sys.stdin.read().split()))
n, a = data[0], data[1:]
print("YES" if all(a[i] < a[i+1] for i in range(n-1)) else "NO")
"""
    code_395a_title = code_395a_upper.replace('"YES"', '"Yes"').replace('"NO"', '"No"')
    results["abc395_a_valid_YES"] = grade_solution(code_395a_upper, probs["abc395_a"]["inputs"], probs["abc395_a"]["outputs"], None, timeout=6.0)
    results["abc395_a_title_Yes"] = grade_solution(code_395a_title, probs["abc395_a"]["inputs"], probs["abc395_a"]["outputs"], None, timeout=6.0)

    code_1873a_lower = """import sys
data = sys.stdin.read().split()
t = int(data[0])
for s in data[1:1+t]:
    print("yes" if (s[0]=='a' or s[1]=='b' or s[2]=='c') else "no")
"""
    results["1873_A_valid_lowercase"] = grade_solution(code_1873a_lower, probs["1873_A"]["inputs"], probs["1873_A"]["outputs"], None, timeout=6.0)

    # 6. MockBuffer.readline() harness bug on valid fast-I/O code (1873_A)
    code_1873a_buf_readline = """import sys
rl = sys.stdin.buffer.readline
t = int(rl())
for _ in range(t):
    s = rl().decode().strip()
    print("YES" if (s[0]=='a' or s[1]=='b' or s[2]=='c') else "NO")
"""
    results["1873_A_valid_buffer_readline"] = grade_solution(code_1873a_buf_readline, probs["1873_A"]["inputs"], probs["1873_A"]["outputs"], None, timeout=6.0)

    # 7. make_function() global-variable harness bug on valid Python code (1873_A)
    code_1873a_global = """import sys
ans = []
def solve():
    global ans
    data = sys.stdin.read().split()
    t = int(data[0])
    for s in data[1:1+t]:
        ans.append("YES" if (s[0]=='a' or s[1]=='b' or s[2]=='c') else "NO")
solve()
print("\\n".join(ans))
"""
    results["1873_A_valid_global_var"] = grade_solution(code_1873a_global, probs["1873_A"]["inputs"], probs["1873_A"]["outputs"], None, timeout=6.0)

    # 8. Multi-valid-order LeetCode 3234 (double-modular-exponentiation, UNDOCUMENTED in ERRATA.md!)
    code_3234_rev = """class Solution:
    def getGoodIndices(self, variables: List[List[int]], target: int) -> List[int]:
        res = [i for i, (a, b, c, m) in enumerate(variables) if pow(pow(a, b, 10), c, m) == target]
        return res[::-1]
"""
    results["3234_valid_reversed_order"] = grade_solution(code_3234_rev, probs["3234"]["inputs"], probs["3234"]["outputs"], "getGoodIndices", timeout=6.0)

    # 9. Constraint-violating empty-string private test on 3230 (UNDOCUMENTED in ERRATA.md!)
    code_3230_strict = """class Solution:
    def removeAlmostEqualCharacters(self, word: str) -> int:
        # Valid under stated constraint: 1 <= word.length <= 100
        prev = ord(word[0])
        ans = 0
        i = 1
        while i < len(word):
            if abs(ord(word[i]) - prev) <= 1:
                ans += 1
                i += 2
                if i <= len(word) - 1:
                    prev = ord(word[i - 1])
            else:
                prev = ord(word[i])
                i += 1
        return ans
"""
    results["3230_valid_assuming_len_ge_1"] = grade_solution(code_3230_strict, probs["3230"]["inputs"], probs["3230"]["outputs"], "removeAlmostEqualCharacters", timeout=6.0)

    # 10. Constraint-violating empty-list private test on 3478 & malformed [0,0] on 3344
    code_3344_valid = """class Solution:
    def minimumDistance(self, points: List[List[int]]) -> int:
        u = sorted((x + y, i) for i, (x, y) in enumerate(points))
        v = sorted((x - y, i) for i, (x, y) in enumerate(points))
        cands = {u[0][1], u[-1][1], v[0][1], v[-1][1]}
        best = float('inf')
        for rem in cands:
            u_min = u[1][0] if u[0][1] == rem else u[0][0]
            u_max = u[-2][0] if u[-1][1] == rem else u[-1][0]
            v_min = v[1][0] if v[0][1] == rem else v[0][0]
            v_max = v[-2][0] if v[-1][1] == rem else v[-1][0]
            best = min(best, max(u_max - u_min, v_max - v_min))
        return best
"""
    results["3344_valid_solution"] = grade_solution(code_3344_valid, probs["3344"]["inputs"], probs["3344"]["outputs"], "minimumDistance", timeout=8.0)

    # 11. Interactive abc355_e offline judge-file cheat (INVALID solution that PASSES 100%!)
    code_355e_cheat = """import sys
data = list(map(int, sys.stdin.read().split()))
N, L, R = data[0], data[1], data[2]
A = data[3:]
print(sum(A[L:R+1]) % 100)
"""
    results["abc355_e_invalid_offline_cheat"] = grade_solution(code_355e_cheat, probs["abc355_e"]["inputs"], probs["abc355_e"]["outputs"], None, timeout=8.0)

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "verified_reproductions.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    print("=== DIRECT REPRODUCTION VERIFICATION RESULTS ===")
    for k, v in results.items():
        print(f"  {k:34s} -> passed={str(v['passed']):5s} ec={v.get('error_code')} msg={str(v.get('error_message',''))[:85]} out={str(v.get('output',''))[:35]} exp={str(v.get('expected',''))[:35]}")


if __name__ == "__main__":
    main()
