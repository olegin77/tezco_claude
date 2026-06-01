#!/usr/bin/env python3
"""PostToolUse(Edit|Write|MultiEdit) — гоняет SwiftLint на сохранённом .swift файле.

Не блокирует (exit 0) — только показывает варнинги сразу после правки.
Поставить линтер: brew install swiftlint.
"""
import sys, os, json, shutil, subprocess


def main():
    try:
        data = json.load(sys.stdin)
    except Exception:
        sys.exit(0)

    ti = data.get("tool_input", {}) or {}
    path = ti.get("file_path") or ti.get("path") or ""
    if not path.endswith(".swift") or not os.path.exists(path):
        sys.exit(0)

    if not shutil.which("swiftlint"):
        print("ℹ️ swiftlint не установлен (brew install swiftlint) — линт пропущен.", file=sys.stderr)
        sys.exit(0)

    try:
        out = subprocess.run(
            ["swiftlint", "lint", "--quiet", "--path", path],
            capture_output=True, text=True, timeout=25,
        )
    except Exception:
        sys.exit(0)

    report = ((out.stdout or "") + (out.stderr or "")).strip()
    if report:
        print("🔎 SwiftLint (%s):\n%s" % (path.rsplit("/", 1)[-1], report), file=sys.stderr)
    sys.exit(0)


if __name__ == "__main__":
    main()
