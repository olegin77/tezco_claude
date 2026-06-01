# tezco_claude — Claude Code Kit для TEZCO iOS

Готовый набор конфигурации Claude Code для проекта **`tezco_swift`** (native iOS,
Swift + SwiftUI, MVVM, custodial crypto/fintech). Поднимает «инженерную» сборку:
**гейты верификации, MCP, оркестрацию, агентов, скиллы, CI** — чтобы Claude сам
собирал, проверял и ревьюил код, а не выдавал доки «✅ COMPLETE» без прогона.

## Быстрый старт

Полная инструкция — в [`INSTALL.md`](./INSTALL.md). Кратко: из корня репозитория
`tezco_swift`:

```bash
cp -R tezco_claude/.claude .
cp tezco_claude/.mcp.json .
mkdir -p .github/workflows && cp tezco_claude/ci/ios.yml .github/workflows/ios.yml
chmod +x .claude/hooks/*.py
echo ".claude/settings.local.json" >> .gitignore
```

Перезапусти Claude Code → `/doctor` (без ошибок), `/hooks` (3 активных хука).

## Структура

```
.claude/
├── CLAUDE.md            доктрина проекта (правила + TEZCO-контекст)
├── settings.json        подключение хуков + permissions
├── skills-lock.json     пины iOS-скиллов (dimillian + twostraws)
├── hooks/               ⚙️ гейты: secrets-guard · swiftlint-on-edit · verify-before-stop (G1+G2)
├── agents/              swift-reviewer · security-auditor · ios-build-resolver · test-author
└── commands/            /ios-build /ios-test /review /fix-p0 /new-feature /cleanup-deadcode
.mcp.json                MCP: XcodeBuild · ios-simulator · github · context7
ci/ios.yml               GitHub Actions: build + lint + test (→ .github/workflows/)
INSTALL.md               подробная установка: MCP, плагины, скиллы, оркестрация
```

## Ключевые правила TEZCO (вшиты в kit)

- **Деньги — только `Decimal`.** Backend (TypeORM) отдаёт `decimal` строкой →
  парсинг `Decimal(string:)`, никогда `Double`.
- **Никаких секретов в коде/plist** — только `Secrets.xcconfig` (gitignored) + `$(VAR)`.
- **«Готово» = собирается + тесты зелёные** (enforce'ит `verify-before-stop`).
- API: `back.tezco.uz/customer`. Бренд: dark fintech, Orange `#FF6B2B` / Blue `#0099CC`.

---

> Референс конфигурации владельца: [`olegin77/claude-olegin77`](https://github.com/olegin77/claude-olegin77).
