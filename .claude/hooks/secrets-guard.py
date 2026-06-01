#!/usr/bin/env python3
"""PreToolUse(Edit|Write|MultiEdit) — блокирует запись секретов в коммитимые файлы.

Exit 2 + stderr => операция блокируется, причина уходит обратно в Claude.
Разрешено: Secrets.xcconfig (он в .gitignore) и очевидные плейсхолдеры.
Обход: CLAUDE_ALLOW_SECRETS=1.
"""
import sys, os, re, json


def main():
    try:
        data = json.load(sys.stdin)
    except Exception:
        sys.exit(0)  # не ломаем инструмент на кривом stdin

    ti = data.get("tool_input", {}) or {}
    path = ti.get("file_path") or ti.get("path") or ""

    chunks = []
    if "content" in ti:
        chunks.append(str(ti["content"]))
    if "new_string" in ti:
        chunks.append(str(ti["new_string"]))
    for e in ti.get("edits", []) or []:
        if isinstance(e, dict) and "new_string" in e:
            chunks.append(str(e["new_string"]))
    text = "\n".join(chunks)
    if not text:
        sys.exit(0)

    base = path.rsplit("/", 1)[-1]
    if base == "Secrets.xcconfig":          # санкционированный дом для секретов
        sys.exit(0)
    if not re.search(r"\.(swift|plist|xcconfig|json|h|m|entitlements)$", path):
        sys.exit(0)

    placeholder = re.compile(
        r"\$\(|YOUR_|XXXX|<[^>]*>|example\.com|placeholder|template|changeme|\.\.\.",
        re.I,
    )
    patterns = {
        "Telegram bot token": r"\b\d{8,10}:[A-Za-z0-9_-]{35}\b",
        "OpenAI/Anthropic key": r"\bsk-(?:ant-)?[A-Za-z0-9_-]{20,}\b",
        "AWS access key": r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b",
        "Google API key": r"\bAIza[0-9A-Za-z_-]{35}\b",
        "Private key block": r"-----BEGIN (?:RSA |EC )?PRIVATE KEY-----",
        "Secret assignment": r"(?i)(api[_-]?key|secret|password|passwd|token|bearer)\s*[:=]\s*[\"'][A-Za-z0-9_\-./+]{12,}[\"']",
    }

    hits = []
    for name, pat in patterns.items():
        for m in re.finditer(pat, text):
            ls = text.rfind("\n", 0, m.start()) + 1
            le = text.find("\n", m.end())
            line = text[ls: le if le != -1 else len(text)]
            if placeholder.search(line):
                continue
            hits.append((name, m.group(0)[:12] + "…"))

    if hits:
        if os.environ.get("CLAUDE_ALLOW_SECRETS") == "1":
            sys.exit(0)
        msg = ["🛑 secrets-guard: похоже на секрет в коммитимом файле «%s»:" % (base or path)]
        for name, frag in hits:
            msg.append("  • %s  (%s)" % (name, frag))
        msg.append("Секреты → только в Secrets.xcconfig (в .gitignore) и через $(VAR) в Info.plist.")
        msg.append("Ложное срабатывание? Обход: CLAUDE_ALLOW_SECRETS=1.")
        print("\n".join(msg), file=sys.stderr)
        sys.exit(2)

    sys.exit(0)


if __name__ == "__main__":
    main()
