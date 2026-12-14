import ast
from pathlib import Path


def test_no_hardcoded_paths_in_src() -> None:
    """src/uvproject/配下（constantsを除く）にパス文字列の直書きがないか検証する"""
    src_dir = Path("src/uvproject")
    for py_file in src_dir.rglob("*.py"):
        if "constants" in py_file.parts:
            continue
        tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, str):
                if "/" in node.value and not node.value.startswith("http"):
                    msg = f"{py_file}:{node.lineno} パス直書き検知: '{node.value}'"
                    raise AssertionError(msg)
