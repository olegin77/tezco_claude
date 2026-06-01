# TEZCO iOS — Claude Code Kit · INSTALL

Готовый набор для проекта `tezco_swift`. Цель: за 15 минут поднять у тебя ту же
«инженерную» сборку Claude Code, что и у владельца проекта — **гейты верификации,
MCP, оркестрация, агенты, скиллы, плагины** — чтобы Claude сам собирал, проверял и
ревьюил код, а не писал доки «✅ COMPLETE» без прогона.

> Этот kit основан на реальном аудите твоего репо (`AUDIT_REPORT.md`: 75 находок,
> 9 P0, 0 тестов на 25k строк). Он закрывает корневую причину: **нет верификации**.

---

## 0. Что внутри

```
tezco-claude-kit/
├── INSTALL.md              ← ты здесь
├── .mcp.json               → копировать в КОРЕНЬ репо (рядом с tezco_ios.xcodeproj)
├── ci/
│   └── ios.yml             → копировать в .github/workflows/ios.yml
└── .claude/                → копировать целиком в КОРЕНЬ репо
    ├── CLAUDE.md           доктрина проекта (правила, которые Claude читает всегда)
    ├── settings.json       подключение хуков + permissions + routing
    ├── skills-lock.json    пины iOS-скиллов (твои 7 + как добрать)
    ├── hooks/              ⚙️ ГЛАВНОЕ — автоматические гейты
    │   ├── secrets-guard.py        блок коммита секретов в код/plist
    │   ├── swiftlint-on-edit.py    линт .swift при каждом сохранении
    │   └── verify-before-stop.py   G1 build + G2 test ПЕРЕД «готово»
    ├── agents/             субагенты (ревью/секьюрити/билд-фикс/тесты)
    │   ├── swift-reviewer.md
    │   ├── security-auditor.md
    │   ├── ios-build-resolver.md
    │   └── test-author.md
    └── commands/           слэш-команды
        ├── ios-build.md
        ├── ios-test.md
        ├── review.md
        ├── fix-p0.md
        ├── new-feature.md
        └── cleanup-deadcode.md
```

---

## 1. Установка за 5 шагов

```bash
# из корня репозитория tezco_swift:
cp -R /путь/к/tezco-claude-kit/.claude .
cp /путь/к/tezco-claude-kit/.mcp.json .
mkdir -p .github/workflows && cp /путь/к/tezco-claude-kit/ci/ios.yml .github/workflows/ios.yml
chmod +x .claude/hooks/*.py

# проверь, что .claude/settings.local.json не коммитится:
echo ".claude/settings.local.json" >> .gitignore
```

Перезапусти Claude Code в репо — хуки и `CLAUDE.md` подхватятся автоматически.
Проверка: `/doctor` (должно быть без ошибок), затем `/hooks` покажет 3 активных хука.

---

## 2. MCP-серверы — откуда и что брать

MCP даёт Claude руки: собрать проект, запустить симулятор, читать доки Apple, ходить
в GitHub. Все серверы ставятся через `npx` (нужен Node 18+: `brew install node`).

`.mcp.json` уже настроен на 4 сервера. Подключи их CLI-командами (один раз):

```bash
# 1) XcodeBuildMCP — сборка, запуск на симуляторе/устройстве, swift build
#    репо: github.com/cameroncooke/XcodeBuildMCP
claude mcp add xcodebuild -- npx -y xcodebuildmcp@latest

# 2) ios-simulator-mcp — скриншоты, тапы, видео, лог симулятора
#    репо: github.com/joshuayoes/ios-simulator-mcp
claude mcp add ios-simulator -- npx -y ios-simulator-mcp

# 3) GitHub — PR/issues/поиск кода (нужен Personal Access Token)
export GITHUB_PAT=ghp_xxx   # создать: github.com/settings/tokens (repo scope)
claude mcp add github -e GITHUB_PERSONAL_ACCESS_TOKEN=$GITHUB_PAT -- npx -y @modelcontextprotocol/server-github

# 4) Context7 — актуальная документация Apple/SwiftUI SDK прямо в контекст
#    репо: github.com/upstash/context7
claude mcp add context7 -- npx -y @upstash/context7-mcp
```

Проверка: `claude mcp list` → все 4 «connected». Дальше можно просить:
«собери на iPhone 15 симуляторе», «сделай скриншот HomeView», «проверь актуальный
SwiftUI API для NavigationStack» — Claude сделает сам.

> `.mcp.json` лежит в репо (project scope), но **токены не коммить** — они в env.

---

## 2b. Связанные репозитории (анализ git)

Чтобы Claude сразу знал, откуда брать контекст:

| Репо | Что | Зачем в сборке |
|---|---|---|
| `olegin77/tezco_swift` | этот iOS-проект | основной scope GitHub MCP (PR, issues, дифф) |
| **`olegin77/claude-olegin77`** | **эталонный Claude-конфиг владельца** («Autonomous Factory v7»: хуки, design-first pipeline, wave-оркестрация) | референс — отсюда углубляй гейты/оркестрацию, если захочешь больше |
| backend NestJS @ `back.tezco.uz/customer` | 9 микросервисов (приватный / на сервере `46.101.119.165:/root/tezco`) | источник API-контракта; помни: деньги — строками (TypeORM `decimal`) |

Через GitHub MCP проси, например:
- «покажи открытые PR в `olegin77/tezco_swift`»
- «сверь мой `APIClient`/DTO с контрактом customer-API»
- «глянь, как устроены хуки в `olegin77/claude-olegin77`, и предложи аналог»

> ⚠️ **Не путать:** публичные `tezco-*`, `tezcode-*`, `tezcom*`, `tezcoservices` на GitHub —
> это ДРУГИЕ компании (Tezco — частое имя). Наш проект живёт только под `olegin77`.

---

## 3. Плагины — маркетплейсы экспертных скиллов/агентов

Плагины = готовые пакеты скиллов и субагентов. Для iOS бери эти (один раз):

```bash
# Apple-скиллы (SwiftUI, Swift Concurrency, Testing, Security, HIG и т.д.)
/plugin marketplace add anthropics/claude-code
/plugin install apple-skills

# Compound Engineering — ревьюеры/коммит/PR/дебаг от Every
/plugin marketplace add EveryInc/compound-engineering
/plugin install compound-engineering
```

После установки появятся, например: `swiftui-expert`, `apple-skills:swift-testing`,
`apple-skills:ios-security`, `compound-engineering:ce-swift-ios-reviewer`,
`compound-engineering:ce-commit-push-pr`. `CLAUDE.md` уже на них ссылается.

---

## 4. Скиллы — твои + чем добрать

У тебя уже отлично: `skills-lock.json` пинит 7 комьюнити-скиллов по SHA-256
(dimillian + twostraws). Это правильная supply-chain гигиена — оставляем.

Чего не хватало (закрывается плагином `apple-skills` из шага 3):
- **тестирование** → `apple-skills:swift-testing`
- **безопасность** → `apple-skills:ios-security`
- **HIG/дизайн** → `apple-skills:hig`, `apple-skills:ios-ui-craft`

Локальные скиллы тянутся командой (если используешь skills-tool):
```bash
npx @skills/cli sync   # читает skills-lock.json, проверяет хеши
```

---

## 5. Оркестрация — как Claude делает много за раз

Когда задача крупная (новая фича + тесты + ревью, или рефактор N экранов), проси
явно: **«используй workflow»** или **«запусти агентов параллельно»**. Claude
запустит нативный Workflow tool (pipeline/parallel) — несколько субагентов работают
одновременно: один пишет код, другой тесты, третий ревьюит. Для 2–4 независимых
кусков хватает обычного параллельного запуска агентов.

Готовый сценарий: `/review` запускает `swift-reviewer` + `security-auditor`
параллельно по текущему диффу.

---

## 6. Гейты (хуки) — почему это главное

Это то, чего у тебя не было и из-за чего доки врали «COMPLETE»:

| Хук | Когда | Что делает |
|---|---|---|
| `secrets-guard.py` | перед Edit/Write | блокирует запись токена/ключа/пароля в код, plist, xcconfig |
| `swiftlint-on-edit.py` | после Edit/Write `.swift` | гоняет SwiftLint, показывает варнинги сразу |
| `verify-before-stop.py` | перед тем как Claude скажет «готово» | **G1: проект собирается** (`xcodebuild build`) + **G2: тесты зелёные** (если есть test-таргет). Не соберётся → «готово» не будет |

Поставь SwiftLint: `brew install swiftlint`.

Временно обойти гейт (например, WIP-коммит): `export CLAUDE_SKIP_VERIFY=1` или
`touch /tmp/tezco-verify-skip`. **Не делай это привычкой** — гейт и есть страховка.

---

## 7. Первые шаги после установки (рекомендованный порядок)

1. `/fix-p0` — Claude пройдёт по 9 критическим находкам из `AUDIT_REPORT.md`
   (fake-PII на `/transfers`, нет cert pinning, PIN без lockout, биометрия не
   привязана к Keychain, Double вместо Decimal для денег).
2. `/cleanup-deadcode` — снести 941 строку `*_Redesigned.swift` и схлопнуть
   redesign-доки, выбрать ОДНУ дизайн-систему (ModernComponents vs Glass).
3. `/ios-test` → создать test-таргет и первые тесты на `BaseViewModel` + сетап
   `TradingService` (агент `test-author` сгенерит каркас).
4. С этого момента `verify-before-stop` начнёт реально гонять build+test.

---

## 8. Фронт (SwiftUI) — что подтянуть в первую очередь

Подробности — в `.claude/CLAUDE.md` → раздел FRONTEND. Кратко:
- **Одна дизайн-система.** Сейчас параллельно живут `ModernComponents` и «Glass» +
  235 хардкод `Color(hex:)`. Вынеси цвета/шрифты/отступы в design tokens
  (`Styles/Tokens.swift`), запрети хардкод hex (ловит ревьюер).
- **Разнеси гигантские вьюхи.** `SwapScreenView.swift` (32 КБ) → вынеси состояние и
  бизнес-логику в `SwapViewModel: BaseViewModel`. Используй скилл
  `swiftui-view-refactor`.
- **Liquid Glass / современный SwiftUI** — скилл `swiftui-liquid-glass` +
  `apple-skills:ios-liquid-glass`.
- **Доступность и Dynamic Type** — `apple-skills:ios-accessibility`; проверь экраны
  на xxxLarge шрифте и в тёмной теме (команда `/dark-mode-check` уже была у тебя).
- **109 `print()`** → замени на `os.Logger` (ловит ревьюер).

Проси: «отрефактори SwapScreenView по MVVM, вынеси логику в SwapViewModel,
используй swiftui-view-refactor» — Claude сделает с проверкой сборки на выходе.
