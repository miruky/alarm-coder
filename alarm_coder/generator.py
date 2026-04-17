"""問題の生成（Anthropic API + 組み込み問題のフォールバック）"""

import json
import random
import os

try:
    import anthropic

    HAS_ANTHROPIC = True
except ImportError:
    HAS_ANTHROPIC = False

CATEGORIES = [
    "文字列操作",
    "リスト操作",
    "辞書操作",
    "数学",
    "再帰",
    "ソート・探索",
    "スタック・キュー",
]

DIFFICULTIES = ["Easy", "Medium"]

GENERATION_PROMPT = """あなたはプログラミング教育の専門家です。
Pythonのコーディング問題を1問、JSON形式で生成してください。

条件:
- カテゴリ: {category}
- 難易度: {difficulty}
- 5〜10分で解ける難易度
- 明確な入出力仕様
- テストケースは5つ以上（エッジケース含む）
- 実践的で教育的価値のある問題

以下のJSON形式 **のみ** を出力してください:
{{
  "title": "問題タイトル（日本語）",
  "difficulty": "{difficulty}",
  "category": "{category}",
  "description": "問題の説明。関数シグネチャと入出力例を含む",
  "function_name": "snake_case_function_name",
  "test_code": "assert文のテストコード。各テストの前に # コメントで説明",
  "solution": "模範解答コード",
  "explanation": "解説。アルゴリズム、計算量、ポイント、模範解答を含む"
}}"""


def generate_problem() -> dict:
    """問題を生成する"""
    if HAS_ANTHROPIC and os.environ.get("ANTHROPIC_API_KEY"):
        return _generate_with_api()
    return _get_builtin_problem()


def _generate_with_api() -> dict:
    """Claude API で問題を生成"""
    client = anthropic.Anthropic()
    category = random.choice(CATEGORIES)
    difficulty = random.choice(DIFFICULTIES)

    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=4000,
        messages=[
            {
                "role": "user",
                "content": GENERATION_PROMPT.format(
                    category=category, difficulty=difficulty
                ),
            }
        ],
    )

    text = response.content[0].text.strip()
    if "```json" in text:
        text = text.split("```json")[1].split("```")[0]
    elif "```" in text:
        text = text.split("```")[1].split("```")[0]

    return json.loads(text)


def _get_builtin_problem() -> dict:
    """組み込み問題からランダムに選択"""
    return random.choice(BUILTIN_PROBLEMS)


BUILTIN_PROBLEMS = [
    {
        "title": "リストの重複除去（順序保持）",
        "difficulty": "Easy",
        "category": "リスト操作",
        "description": (
            "与えられたリストから重複する要素を除去し、\n"
            "元の出現順序を保ったまま新しいリストを返してください。\n\n"
            "関数シグネチャ:\n"
            "  def remove_duplicates(lst: list) -> list\n\n"
            "例:\n"
            "  remove_duplicates([1, 2, 3, 2, 1, 4]) => [1, 2, 3, 4]\n"
            "  remove_duplicates(['a', 'b', 'a', 'c']) => ['a', 'b', 'c']"
        ),
        "function_name": "remove_duplicates",
        "test_code": (
            "# 基本ケース\n"
            "assert remove_duplicates([1, 2, 3, 2, 1, 4]) == [1, 2, 3, 4]\n"
            "# 文字列\n"
            "assert remove_duplicates(['a', 'b', 'a', 'c']) == ['a', 'b', 'c']\n"
            "# 空リスト\n"
            "assert remove_duplicates([]) == []\n"
            "# 重複なし\n"
            "assert remove_duplicates([1, 2, 3]) == [1, 2, 3]\n"
            "# 全て同じ\n"
            "assert remove_duplicates([5, 5, 5]) == [5]"
        ),
        "solution": (
            "def remove_duplicates(lst):\n"
            "    seen = set()\n"
            "    result = []\n"
            "    for item in lst:\n"
            "        if item not in seen:\n"
            "            seen.add(item)\n"
            "            result.append(item)\n"
            "    return result"
        ),
        "explanation": (
            "【解法】setで既出要素を記録しながらリストを走査する。\n\n"
            "模範解答:\n"
            "def remove_duplicates(lst):\n"
            "    seen = set()\n"
            "    result = []\n"
            "    for item in lst:\n"
            "        if item not in seen:\n"
            "            seen.add(item)\n"
            "            result.append(item)\n"
            "    return result\n\n"
            "ポイント:\n"
            "- dict.fromkeys(lst) でも実現可能（Python 3.7+ で順序保証）\n"
            "- set の探索は O(1) → 全体 O(n)\n"
            "- list(set(lst)) だと順序が保証されない"
        ),
    },
    {
        "title": "FizzBuzz リスト生成",
        "difficulty": "Easy",
        "category": "数学",
        "description": (
            "1 から n までの FizzBuzz 結果をリストで返してください。\n"
            "3の倍数なら 'Fizz'、5の倍数なら 'Buzz'、\n"
            "両方の倍数なら 'FizzBuzz'、それ以外は数値の文字列。\n\n"
            "関数シグネチャ:\n"
            "  def fizzbuzz(n: int) -> list[str]\n\n"
            "例:\n"
            "  fizzbuzz(5) => ['1', '2', 'Fizz', '4', 'Buzz']"
        ),
        "function_name": "fizzbuzz",
        "test_code": (
            "# 基本ケース\n"
            "assert fizzbuzz(5) == ['1', '2', 'Fizz', '4', 'Buzz']\n"
            "# FizzBuzz\n"
            "assert fizzbuzz(15)[-1] == 'FizzBuzz'\n"
            "# 1だけ\n"
            "assert fizzbuzz(1) == ['1']\n"
            "# 3まで\n"
            "assert fizzbuzz(3) == ['1', '2', 'Fizz']\n"
            "# 長さの確認\n"
            "assert len(fizzbuzz(100)) == 100"
        ),
        "solution": (
            "def fizzbuzz(n):\n"
            "    result = []\n"
            "    for i in range(1, n + 1):\n"
            "        if i % 15 == 0:\n"
            "            result.append('FizzBuzz')\n"
            "        elif i % 3 == 0:\n"
            "            result.append('Fizz')\n"
            "        elif i % 5 == 0:\n"
            "            result.append('Buzz')\n"
            "        else:\n"
            "            result.append(str(i))\n"
            "    return result"
        ),
        "explanation": (
            "【解法】15の倍数を最初にチェックするのがポイント。\n\n"
            "模範解答:\n"
            "def fizzbuzz(n):\n"
            "    result = []\n"
            "    for i in range(1, n + 1):\n"
            "        if i % 15 == 0: result.append('FizzBuzz')\n"
            "        elif i % 3 == 0: result.append('Fizz')\n"
            "        elif i % 5 == 0: result.append('Buzz')\n"
            "        else: result.append(str(i))\n"
            "    return result\n\n"
            "ポイント:\n"
            "- 15 = 3*5 なので i%15==0 で両方の倍数を判定\n"
            "- 条件の順序が重要（15の倍数を先に判定）"
        ),
    },
    {
        "title": "回文判定",
        "difficulty": "Easy",
        "category": "文字列操作",
        "description": (
            "与えられた文字列が回文かどうかを判定してください。\n"
            "大文字小文字を区別せず、英数字のみを対象とします。\n\n"
            "関数シグネチャ:\n"
            "  def is_palindrome(s: str) -> bool\n\n"
            "例:\n"
            "  is_palindrome('A man a plan a canal Panama') => True\n"
            "  is_palindrome('hello') => False"
        ),
        "function_name": "is_palindrome",
        "test_code": (
            "# スペース含む回文\n"
            "assert is_palindrome('A man a plan a canal Panama') == True\n"
            "# 非回文\n"
            "assert is_palindrome('hello') == False\n"
            "# 空文字列\n"
            "assert is_palindrome('') == True\n"
            "# 記号含む\n"
            "assert is_palindrome('race a car') == False\n"
            "# 数字含む回文\n"
            "assert is_palindrome('12321') == True"
        ),
        "solution": (
            "def is_palindrome(s):\n"
            "    cleaned = ''.join(c.lower() for c in s if c.isalnum())\n"
            "    return cleaned == cleaned[::-1]"
        ),
        "explanation": (
            "【解法】英数字のみ抽出 → 小文字変換 → 反転と比較。\n\n"
            "模範解答:\n"
            "def is_palindrome(s):\n"
            "    cleaned = ''.join(c.lower() for c in s if c.isalnum())\n"
            "    return cleaned == cleaned[::-1]\n\n"
            "ポイント:\n"
            "- isalnum() で英数字以外を除去\n"
            "- スライス [::-1] で文字列を反転\n"
            "- 計算量: O(n)"
        ),
    },
    {
        "title": "アナグラム判定",
        "difficulty": "Easy",
        "category": "文字列操作",
        "description": (
            "2つの文字列がアナグラム（同じ文字の並び替え）かどうか判定してください。\n"
            "大文字小文字を区別せず、スペースは無視します。\n\n"
            "関数シグネチャ:\n"
            "  def is_anagram(s1: str, s2: str) -> bool\n\n"
            "例:\n"
            "  is_anagram('listen', 'silent') => True\n"
            "  is_anagram('hello', 'world') => False"
        ),
        "function_name": "is_anagram",
        "test_code": (
            "# 基本\n"
            "assert is_anagram('listen', 'silent') == True\n"
            "# 非アナグラム\n"
            "assert is_anagram('hello', 'world') == False\n"
            "# 大文字小文字\n"
            "assert is_anagram('Triangle', 'Integral') == True\n"
            "# 空文字列\n"
            "assert is_anagram('', '') == True\n"
            "# 長さ違い\n"
            "assert is_anagram('abc', 'abcd') == False"
        ),
        "solution": (
            "def is_anagram(s1, s2):\n"
            "    from collections import Counter\n"
            "    c1 = Counter(s1.lower().replace(' ', ''))\n"
            "    c2 = Counter(s2.lower().replace(' ', ''))\n"
            "    return c1 == c2"
        ),
        "explanation": (
            "【解法】Counter で文字の出現回数を比較。\n\n"
            "模範解答:\n"
            "from collections import Counter\n"
            "def is_anagram(s1, s2):\n"
            "    c1 = Counter(s1.lower().replace(' ', ''))\n"
            "    c2 = Counter(s2.lower().replace(' ', ''))\n"
            "    return c1 == c2\n\n"
            "ポイント:\n"
            "- Counter 同士は == で比較可能\n"
            "- sorted() で並べ替えて比較する方法もある\n"
            "- 計算量: O(n)"
        ),
    },
    {
        "title": "括弧の対応チェック",
        "difficulty": "Medium",
        "category": "スタック・キュー",
        "description": (
            "括弧 (), {}, [] のみで構成された文字列が\n"
            "正しく対応しているかどうか判定してください。\n\n"
            "関数シグネチャ:\n"
            "  def is_valid_brackets(s: str) -> bool\n\n"
            "例:\n"
            "  is_valid_brackets('()[]{}') => True\n"
            "  is_valid_brackets('([)]') => False\n"
            "  is_valid_brackets('{[]}') => True"
        ),
        "function_name": "is_valid_brackets",
        "test_code": (
            "# 正しい括弧\n"
            "assert is_valid_brackets('()[]{}') == True\n"
            "# 交差\n"
            "assert is_valid_brackets('([)]') == False\n"
            "# ネスト\n"
            "assert is_valid_brackets('{[]}') == True\n"
            "# 空文字列\n"
            "assert is_valid_brackets('') == True\n"
            "# 閉じ括弧のみ\n"
            "assert is_valid_brackets(')') == False\n"
            "# 深いネスト\n"
            "assert is_valid_brackets('({[()]})') == True"
        ),
        "solution": (
            "def is_valid_brackets(s):\n"
            "    stack = []\n"
            "    pairs = {')': '(', '}': '{', ']': '['}\n"
            "    for c in s:\n"
            "        if c in '({[':\n"
            "            stack.append(c)\n"
            "        elif c in pairs:\n"
            "            if not stack or stack[-1] != pairs[c]:\n"
            "                return False\n"
            "            stack.pop()\n"
            "    return len(stack) == 0"
        ),
        "explanation": (
            "【解法】スタックで開き括弧を管理し、閉じ括弧が来たら対応を確認。\n\n"
            "模範解答:\n"
            "def is_valid_brackets(s):\n"
            "    stack = []\n"
            "    pairs = {')': '(', '}': '{', ']': '['}\n"
            "    for c in s:\n"
            "        if c in '({[':\n"
            "            stack.append(c)\n"
            "        elif c in pairs:\n"
            "            if not stack or stack[-1] != pairs[c]:\n"
            "                return False\n"
            "            stack.pop()\n"
            "    return len(stack) == 0\n\n"
            "ポイント:\n"
            "- LIFO 構造が括弧の入れ子に対応\n"
            "- 辞書で閉じ括弧→開き括弧のマッピング\n"
            "- 計算量: O(n)"
        ),
    },
    {
        "title": "最大部分配列和（Kadane's Algorithm）",
        "difficulty": "Medium",
        "category": "リスト操作",
        "description": (
            "整数のリストが与えられたとき、\n"
            "連続する部分配列の和の最大値を返してください。\n\n"
            "関数シグネチャ:\n"
            "  def max_subarray_sum(nums: list[int]) -> int\n\n"
            "例:\n"
            "  max_subarray_sum([-2,1,-3,4,-1,2,1,-5,4]) => 6\n"
            "  （部分配列 [4,-1,2,1] の和）"
        ),
        "function_name": "max_subarray_sum",
        "test_code": (
            "# 基本ケース\n"
            "assert max_subarray_sum([-2,1,-3,4,-1,2,1,-5,4]) == 6\n"
            "# 全て正\n"
            "assert max_subarray_sum([1,2,3,4]) == 10\n"
            "# 全て負\n"
            "assert max_subarray_sum([-1,-2,-3]) == -1\n"
            "# 単一要素\n"
            "assert max_subarray_sum([5]) == 5\n"
            "# 負と正の混合\n"
            "assert max_subarray_sum([-1, 3, -2, 5, -1]) == 6"
        ),
        "solution": (
            "def max_subarray_sum(nums):\n"
            "    max_sum = nums[0]\n"
            "    current = nums[0]\n"
            "    for num in nums[1:]:\n"
            "        current = max(num, current + num)\n"
            "        max_sum = max(max_sum, current)\n"
            "    return max_sum"
        ),
        "explanation": (
            "【解法】Kadane's Algorithm\n\n"
            "模範解答:\n"
            "def max_subarray_sum(nums):\n"
            "    max_sum = nums[0]\n"
            "    current = nums[0]\n"
            "    for num in nums[1:]:\n"
            "        current = max(num, current + num)\n"
            "        max_sum = max(max_sum, current)\n"
            "    return max_sum\n\n"
            "ポイント:\n"
            "- 各要素で「新しく始める or 続ける」を判断\n"
            "- current = max(num, current + num) が核心\n"
            "- 計算量: O(n)、空間: O(1)"
        ),
    },
    {
        "title": "ローマ数字から整数への変換",
        "difficulty": "Easy",
        "category": "文字列操作",
        "description": (
            "ローマ数字の文字列を整数に変換してください。\n"
            "I=1, V=5, X=10, L=50, C=100, D=500, M=1000\n"
            "IV=4, IX=9 のように小さい値が前にあると減算。\n\n"
            "関数シグネチャ:\n"
            "  def roman_to_int(s: str) -> int\n\n"
            "例:\n"
            "  roman_to_int('III') => 3\n"
            "  roman_to_int('XLII') => 42"
        ),
        "function_name": "roman_to_int",
        "test_code": (
            "# 基本\n"
            "assert roman_to_int('III') == 3\n"
            "# 減算ルール\n"
            "assert roman_to_int('IV') == 4\n"
            "# 複合\n"
            "assert roman_to_int('XLII') == 42\n"
            "# 大きい数\n"
            "assert roman_to_int('MCMXCIV') == 1994\n"
            "# 最小\n"
            "assert roman_to_int('I') == 1"
        ),
        "solution": (
            "def roman_to_int(s):\n"
            "    values = {'I':1,'V':5,'X':10,'L':50,'C':100,'D':500,'M':1000}\n"
            "    total = 0\n"
            "    for i in range(len(s)):\n"
            "        if i + 1 < len(s) and values[s[i]] < values[s[i+1]]:\n"
            "            total -= values[s[i]]\n"
            "        else:\n"
            "            total += values[s[i]]\n"
            "    return total"
        ),
        "explanation": (
            "【解法】右隣が大きければ減算、そうでなければ加算。\n\n"
            "模範解答:\n"
            "def roman_to_int(s):\n"
            "    values = {'I':1,'V':5,'X':10,'L':50,'C':100,'D':500,'M':1000}\n"
            "    total = 0\n"
            "    for i in range(len(s)):\n"
            "        if i+1 < len(s) and values[s[i]] < values[s[i+1]]:\n"
            "            total -= values[s[i]]\n"
            "        else:\n"
            "            total += values[s[i]]\n"
            "    return total\n\n"
            "ポイント:\n"
            "- IV=4 は I(-1) + V(5) と解釈\n"
            "- 右から走査する解法もある\n"
            "- 計算量: O(n)"
        ),
    },
    {
        "title": "文字列の圧縮",
        "difficulty": "Easy",
        "category": "文字列操作",
        "description": (
            "連続する同じ文字をカウント付きで圧縮してください。\n"
            "圧縮した結果が元の文字列より長い場合は元の文字列を返します。\n\n"
            "関数シグネチャ:\n"
            "  def compress(s: str) -> str\n\n"
            "例:\n"
            "  compress('aabcccccaaa') => 'a2b1c5a3'\n"
            "  compress('abc') => 'abc'（圧縮すると 'a1b1c1' で長くなるため）"
        ),
        "function_name": "compress",
        "test_code": (
            "# 基本\n"
            "assert compress('aabcccccaaa') == 'a2b1c5a3'\n"
            "# 圧縮不要\n"
            "assert compress('abc') == 'abc'\n"
            "# 全て同じ\n"
            "assert compress('aaaa') == 'a4'\n"
            "# 空文字列\n"
            "assert compress('') == ''\n"
            "# 1文字\n"
            "assert compress('a') == 'a'"
        ),
        "solution": (
            "def compress(s):\n"
            "    if not s:\n"
            "        return s\n"
            "    result = []\n"
            "    count = 1\n"
            "    for i in range(1, len(s)):\n"
            "        if s[i] == s[i-1]:\n"
            "            count += 1\n"
            "        else:\n"
            "            result.append(f'{s[i-1]}{count}')\n"
            "            count = 1\n"
            "    result.append(f'{s[-1]}{count}')\n"
            "    compressed = ''.join(result)\n"
            "    return compressed if len(compressed) < len(s) else s"
        ),
        "explanation": (
            "【解法】連続文字をカウントし、圧縮結果が短い場合のみ返す。\n\n"
            "模範解答:\n"
            "def compress(s):\n"
            "    if not s: return s\n"
            "    result, count = [], 1\n"
            "    for i in range(1, len(s)):\n"
            "        if s[i] == s[i-1]: count += 1\n"
            "        else:\n"
            "            result.append(f'{s[i-1]}{count}')\n"
            "            count = 1\n"
            "    result.append(f'{s[-1]}{count}')\n"
            "    compressed = ''.join(result)\n"
            "    return compressed if len(compressed) < len(s) else s\n\n"
            "ポイント:\n"
            "- 最後の文字グループの追加を忘れずに\n"
            "- 計算量: O(n)"
        ),
    },
    {
        "title": "二分探索",
        "difficulty": "Easy",
        "category": "ソート・探索",
        "description": (
            "ソート済みリストから指定された値のインデックスを返してください。\n"
            "値が存在しない場合は -1 を返します。\n"
            "組み込みの index() や bisect は使わないでください。\n\n"
            "関数シグネチャ:\n"
            "  def binary_search(arr: list[int], target: int) -> int\n\n"
            "例:\n"
            "  binary_search([1, 3, 5, 7, 9], 5) => 2\n"
            "  binary_search([1, 3, 5, 7, 9], 4) => -1"
        ),
        "function_name": "binary_search",
        "test_code": (
            "# 見つかる\n"
            "assert binary_search([1, 3, 5, 7, 9], 5) == 2\n"
            "# 見つからない\n"
            "assert binary_search([1, 3, 5, 7, 9], 4) == -1\n"
            "# 先頭\n"
            "assert binary_search([1, 3, 5, 7, 9], 1) == 0\n"
            "# 末尾\n"
            "assert binary_search([1, 3, 5, 7, 9], 9) == 4\n"
            "# 空リスト\n"
            "assert binary_search([], 1) == -1"
        ),
        "solution": (
            "def binary_search(arr, target):\n"
            "    left, right = 0, len(arr) - 1\n"
            "    while left <= right:\n"
            "        mid = (left + right) // 2\n"
            "        if arr[mid] == target:\n"
            "            return mid\n"
            "        elif arr[mid] < target:\n"
            "            left = mid + 1\n"
            "        else:\n"
            "            right = mid - 1\n"
            "    return -1"
        ),
        "explanation": (
            "【解法】探索範囲を半分ずつ絞り込む。\n\n"
            "模範解答:\n"
            "def binary_search(arr, target):\n"
            "    left, right = 0, len(arr) - 1\n"
            "    while left <= right:\n"
            "        mid = (left + right) // 2\n"
            "        if arr[mid] == target: return mid\n"
            "        elif arr[mid] < target: left = mid + 1\n"
            "        else: right = mid - 1\n"
            "    return -1\n\n"
            "ポイント:\n"
            "- while left <= right（= を含む）\n"
            "- mid の計算でオーバーフロー対策: left + (right-left)//2\n"
            "- 計算量: O(log n)"
        ),
    },
    {
        "title": "フィボナッチ数列（メモ化）",
        "difficulty": "Easy",
        "category": "再帰",
        "description": (
            "n 番目のフィボナッチ数を返してください（0-indexed）。\n"
            "F(0)=0, F(1)=1, F(n)=F(n-1)+F(n-2)\n"
            "n は 0 以上 40 以下です。効率的に実装してください。\n\n"
            "関数シグネチャ:\n"
            "  def fibonacci(n: int) -> int\n\n"
            "例:\n"
            "  fibonacci(0) => 0\n"
            "  fibonacci(10) => 55"
        ),
        "function_name": "fibonacci",
        "test_code": (
            "# F(0)\n"
            "assert fibonacci(0) == 0\n"
            "# F(1)\n"
            "assert fibonacci(1) == 1\n"
            "# F(10)\n"
            "assert fibonacci(10) == 55\n"
            "# F(20)\n"
            "assert fibonacci(20) == 6765\n"
            "# F(2)\n"
            "assert fibonacci(2) == 1"
        ),
        "solution": (
            "def fibonacci(n):\n"
            "    if n <= 1:\n"
            "        return n\n"
            "    a, b = 0, 1\n"
            "    for _ in range(2, n + 1):\n"
            "        a, b = b, a + b\n"
            "    return b"
        ),
        "explanation": (
            "【解法】ボトムアップで2変数を使って計算する。\n\n"
            "模範解答:\n"
            "def fibonacci(n):\n"
            "    if n <= 1: return n\n"
            "    a, b = 0, 1\n"
            "    for _ in range(2, n + 1):\n"
            "        a, b = b, a + b\n"
            "    return b\n\n"
            "ポイント:\n"
            "- 素朴な再帰は O(2^n) で遅すぎる\n"
            "- メモ化再帰 or ボトムアップ DP で O(n)\n"
            "- 2変数方式なら空間 O(1)"
        ),
    },
]
