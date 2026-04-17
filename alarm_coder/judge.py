"""解答のテスト実行"""

import subprocess
import tempfile
from pathlib import Path


def run_tests(solution_code: str, function_name: str, test_code: str) -> dict:
    """ユーザーの解答をテストする

    solution_code: ユーザーが入力した関数のコード
    function_name: テスト対象の関数名
    test_code: assert 文を含むテストコード
    """
    with tempfile.TemporaryDirectory() as tmpdir:
        solution_file = Path(tmpdir) / "solution.py"
        solution_file.write_text(solution_code, encoding="utf-8")

        test_file = Path(tmpdir) / "run_tests.py"
        test_content = (
            f"import sys\n"
            f"sys.path.insert(0, {str(tmpdir)!r})\n"
            f"from solution import {function_name}\n\n"
            f"passed = 0\n"
            f"failed = 0\n"
            f"failures = []\n\n"
            f"tests = {function_name}_tests\n"
        )
        # assert ベースのテストを try/except でラップして実行
        test_runner = (
            "import traceback\n"
            f"import sys\n"
            f"sys.path.insert(0, {str(tmpdir)!r})\n"
            f"from solution import {function_name}\n\n"
            f"test_code = {test_code!r}\n"
            f"passed = 0\n"
            f"failed = 0\n"
            f"failures = []\n\n"
            f"lines = test_code.strip().split('\\n')\n"
            f"current_test = ''\n"
            f"test_num = 0\n\n"
            "for line in lines:\n"
            "    stripped = line.strip()\n"
            "    if stripped.startswith('#'):\n"
            "        current_test = stripped.lstrip('# ')\n"
            "        continue\n"
            "    if stripped.startswith('assert'):\n"
            "        test_num += 1\n"
            "        try:\n"
            f"            exec(stripped, {{'__builtins__': __builtins__, '{function_name}': {function_name}}})\n"
            "            passed += 1\n"
            "            print(f'PASSED: テスト {test_num} - {current_test}')\n"
            "        except AssertionError as e:\n"
            "            failed += 1\n"
            "            failures.append(f'テスト {test_num}: {current_test} - {stripped}')\n"
            "            print(f'FAILED: テスト {test_num} - {current_test}')\n"
            "        except Exception as e:\n"
            "            failed += 1\n"
            "            failures.append(f'テスト {test_num}: {current_test} - {type(e).__name__}: {e}')\n"
            "            print(f'ERROR: テスト {test_num} - {type(e).__name__}: {e}')\n\n"
            "print(f'\\nRESULT:{passed}/{passed+failed}')\n"
            "if failures:\n"
            "    print('FAILURES:' + '|'.join(failures))\n"
            "else:\n"
            "    print('ALL_PASSED')\n"
        )
        test_file.write_text(test_runner, encoding="utf-8")

        try:
            result = subprocess.run(
                ["python3", str(test_file)],
                capture_output=True,
                text=True,
                timeout=10,
                cwd=tmpdir,
            )

            output = result.stdout + result.stderr
            all_passed = "ALL_PASSED" in output

            failures = []
            if not all_passed:
                for line in output.split("\n"):
                    if line.startswith("FAILED:") or line.startswith("ERROR:"):
                        failures.append(line)
                if "FAILURES:" in output:
                    fail_part = output.split("FAILURES:")[1].strip()
                    failures = fail_part.split("|")
                if not failures and result.stderr:
                    failures = [result.stderr.strip()[:300]]

            # テスト結果を表示
            for line in output.split("\n"):
                if line.startswith(("PASSED:", "FAILED:", "ERROR:", "RESULT:")):
                    print(f"  {line}")

            return {"all_passed": all_passed, "output": output, "failures": failures}

        except subprocess.TimeoutExpired:
            return {
                "all_passed": False,
                "output": "",
                "failures": ["実行がタイムアウトしました（無限ループの可能性があります）"],
            }
        except Exception as e:
            return {
                "all_passed": False,
                "output": "",
                "failures": [f"実行エラー: {e}"],
            }
