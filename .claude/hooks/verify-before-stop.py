#!/usr/bin/env python3
"""Stop hook — гейт «готово»: G1 build + G2 test. Корень проблемы из аудита.

Блокирует завершение (exit 2), пока проект не собирается / тесты не зелёные.
- G1: xcodebuild build (generic/platform=iOS, без симулятора) — обязателен.
- G2: если есть test-таргет → прогон тестов на симуляторе; если тестов нет →
      громкое предупреждение (не блок, чтобы гейт не отключали), сборка зачтена.
Безопасно деградирует: нет macOS / xcodebuild — гейт пропускается (отработает CI).
Кэш по mtime новейшего .swift: повторный Stop без правок не пере-собирает.

Обход: CLAUDE_SKIP_VERIFY=1 / CLAUDE_ALLOW_STOP=1 / touch /tmp/tezco-verify-skip.
"""
import sys, os, json, glob, shutil, subprocess

PROJECT = os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()
STAMP = "/tmp/tezco-verify.stamp"
SIM = os.environ.get("TEZCO_SIM", "iPhone 16")


def allow():
    sys.exit(0)


def block(msg):
    print(msg, file=sys.stderr)
    sys.exit(2)


def newest_swift_mtime():
    files = glob.glob(os.path.join(PROJECT, "**", "*.swift"), recursive=True)
    return max((os.path.getmtime(f) for f in files), default=0.0)


def has_test_target():
    return bool(glob.glob(os.path.join(PROJECT, "**", "*Tests*", "**", "*.swift"), recursive=True)) \
        or bool(glob.glob(os.path.join(PROJECT, "**", "*Tests.swift"), recursive=True))


def main():
    try:
        data = json.load(sys.stdin)
    except Exception:
        data = {}

    if data.get("stop_hook_active"):          # не зацикливаемся
        allow()
    if os.environ.get("CLAUDE_SKIP_VERIFY") == "1" or os.environ.get("CLAUDE_ALLOW_STOP") == "1":
        allow()
    if os.path.exists("/tmp/tezco-verify-skip"):
        allow()
    if not shutil.which("xcodebuild"):
        print("ℹ️ verify-before-stop: xcodebuild не найден (не macOS?) — гейт пропущен, отработает на CI.",
              file=sys.stderr)
        allow()

    ws = glob.glob(os.path.join(PROJECT, "*.xcworkspace"))
    proj = glob.glob(os.path.join(PROJECT, "*.xcodeproj"))
    if not ws and not proj:
        allow()

    newest = newest_swift_mtime()
    if os.path.exists(STAMP):
        try:
            if float(open(STAMP).read().strip() or 0) >= newest:
                allow()                        # с прошлого зелёного ничего не менялось
        except Exception:
            pass

    container = ["-workspace", ws[0]] if ws else ["-project", proj[0]]

    scheme = None
    try:
        listing = subprocess.run(["xcodebuild", "-list", "-json"] + container,
                                 capture_output=True, text=True, timeout=60, cwd=PROJECT)
        info = json.loads(listing.stdout or "{}")
        schemes = (info.get("workspace") or info.get("project") or {}).get("schemes", [])
        scheme = schemes[0] if schemes else None
    except Exception:
        scheme = None
    if not scheme:
        print("ℹ️ verify-before-stop: схема не определена — гейт пропущен.", file=sys.stderr)
        allow()

    base = container + ["-scheme", scheme]

    # G1 — сборка (generic destination: симулятор грузить не нужно)
    b = subprocess.run(
        ["xcodebuild"] + base + ["-destination", "generic/platform=iOS",
                                 "build", "-quiet", "CODE_SIGNING_ALLOWED=NO"],
        capture_output=True, text=True, timeout=600, cwd=PROJECT,
    )
    if b.returncode != 0:
        tail = "\n".join((b.stdout + b.stderr).splitlines()[-25:])
        block("🛑 G1 BUILD FAILED — «готово» не будет, пока проект не собирается:\n"
              + tail + "\n(временный обход: CLAUDE_SKIP_VERIFY=1)")

    # G2 — тесты
    if not has_test_target():
        with open(STAMP, "w") as f:
            f.write(str(newest))
        print("⚠️ G1 OK, но ТЕСТ-ТАРГЕТА НЕТ. Это денежное приложение — заведи тесты (/ios-test). "
              "Сборка зачтена, но это технический долг уровня P0.", file=sys.stderr)
        allow()

    t = subprocess.run(
        ["xcodebuild"] + base + ["-destination", "platform=iOS Simulator,name=%s" % SIM,
                                 "test", "-quiet"],
        capture_output=True, text=True, timeout=900, cwd=PROJECT,
    )
    if t.returncode != 0:
        tail = "\n".join((t.stdout + t.stderr).splitlines()[-25:])
        block("🛑 G2 TESTS FAILED:\n" + tail + "\n(временный обход: CLAUDE_SKIP_VERIFY=1)")

    with open(STAMP, "w") as f:
        f.write(str(newest))
    print("✅ G1 build + G2 tests passed.", file=sys.stderr)
    allow()


if __name__ == "__main__":
    main()
