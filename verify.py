#!/usr/bin/env python3
"""
verify.py — универсальная проверка проекта Brain + Hands Orchestrator.
Корень проекта = папка, где лежит этот скрипт.
Проверяет:
  - наличие AGENTS.md
  - наличие PROGRESS.md (или PROJECT_STATE.md)
  - отсутствие мусора вне папки проекта
  - синтаксис .py файлов
"""

import os
import sys
from pathlib import Path

# Корень проекта — папка скрипта
PROJECT_ROOT = Path(__file__).resolve().parent

def check_files_exist() -> list[str]:
    issues = []
    if not (PROJECT_ROOT / "AGENTS.md").exists():
        issues.append("Отсутствует AGENTS.md")
    if not (PROJECT_ROOT / "PROGRESS.md").exists() and not (PROJECT_ROOT / "PROJECT_STATE.md").exists():
        issues.append("Отсутствует PROGRESS.md или PROJECT_STATE.md")
    return issues

def check_no_garbage() -> list[str]:
    """Файлы вне корня проекта, кроме .venv, node_modules, __pycache__, .git."""
    issues = []
    for root, _dirs, files in os.walk(PROJECT_ROOT):
        root_path = Path(root)
        for f in files:
            file_path = root_path / f
            parts = file_path.parts
            if any(x in parts for x in [".venv", "node_modules", "__pycache__", ".git"]):
                continue
            if file_path.parent != PROJECT_ROOT:
                issues.append(f"Файл вне проекта: {file_path}")
    return issues

def check_python_syntax() -> list[str]:
    issues = []
    for py_file in PROJECT_ROOT.rglob("*.py"):
        try:
            text = py_file.read_text(encoding="utf-8", errors="replace")
            compile(text, str(py_file), "exec")
        except SyntaxError as e:
            issues.append(f"Синтаксическая ошибка в {py_file}: {e}")
        except (OSError, UnicodeDecodeError):
            continue
    return issues

def main() -> None:
    print("=" * 60)
    print(f"Проверка проекта: {PROJECT_ROOT}")
    print("=" * 60)

    # Обязательные файлы
    print("\n--- Проверка обязательных файлов ---")
    file_issues = check_files_exist()
    if file_issues:
        for issue in file_issues:
            print(f"  [FAIL] {issue}")
        sys.exit(1)
    else:
        print("  [OK] Все обязательные файлы найдены")

    # Целостность файлов
    print("\n--- Проверка целостности файлов ---")
    file_issues = check_no_garbage()
    if file_issues:
        for issue in file_issues:
            print(f"  [WARN] {issue}")
    else:
        print("  [OK] Все файлы внутри проекта")

    # Python синтаксис
    print("\n--- Проверка Python синтаксиса ---")
    syntax_issues = check_python_syntax()
    if syntax_issues:
        for issue in syntax_issues:
            print(f"  [FAIL] {issue}")
        sys.exit(1)
    else:
        print("  [OK] Python файлы синтаксически корректны")

    print("\n" + "=" * 60)
    print("*** ALL CHECKS PASSED SUCCESSFULLY ***")
    print("*** Project is ready for Brain + Hands Orchestrator ***")
    print("=" * 60)

if __name__ == "__main__":
    main()