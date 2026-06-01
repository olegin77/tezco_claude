# CLAUDE.md — TEZCO iOS

> Project rules for `tezco_swift`. Claude reads this every session. Communication: RU.
> Code: English. Stack: native iOS, Swift + SwiftUI, MVVM. App: custodial crypto/fintech.
> Highest priority, survives compaction. ONE skill per intent. NEVER chain skills.

---

## PROJECT CONTEXT — TEZCO (учитывать всегда)

- **Backend:** NestJS, **9 микросервисов** (PostgreSQL + Redis + Kafka). iOS общается ТОЛЬКО
  с customer-API: prod `https://back.tezco.uz/customer`, staging
  `https://back.sitpool.org/customer` (см. `APIConfig.swift`). Контейнеры с префиксом `tezco-`.
- **❗ Деньги приходят СТРОКАМИ.** Backend на TypeORM, тип `decimal` сериализуется как
  **string**, не number. На клиенте парсить только `Decimal(string:)` — **никогда** `Double(...)`.
  Это и есть причина правила #1 ниже.
- **UZS:** хранить как целое (тийин = 1/100 сума). Телефон `+998 XX XXX-XX-XX`. Дата `DD.MM.YYYY`.
- **OTP-флоу:** `signup → verify-otp → verify-password → refresh-token`. Эндпоинты, работающие
  до активации аккаунта (`requiresActivation == false`): signup/otp/password/refresh, accounts,
  storageUpload (KYC), propertySettings, userProfile.
- **Интеграции — на стороне backend, НЕ клиента:** HUMO (Bearer), Uzcard SV-GATE / Lockton
  BO-Gate (JSON-RPC 2.0 + Basic Auth), Playmobile (SMS/OTP), Didox.uz (фискализация, E-IMZO).
  Клиент дёргает только `/customer/...`, секреты интеграций в приложение не попадают.
- **Бренд (dark fintech, Stripe-inspired):** Orange `#FF6B2B`, Blue `#0099CC`, тёмная тема.
  Эти значения → в `Styles/Tokens.swift`, не хардкодить `Color(hex:)` по экранам.

---

## DISPATCH — выбери ОДИН скилл/агент под интент

| Интент | Действие |
|---|---|
| Swift / SwiftUI код, экран, фича | `Skill: swiftui-pro` + `Skill: swiftui-ui-patterns` |
| async/await, actor, @MainActor, гонки | `Skill: swift-concurrency-expert` |
| рефактор большой вьюхи | `Skill: swiftui-view-refactor` |
| перформанс, лаги, рекомпозиция | `Skill: swiftui-performance-audit` |
| Liquid Glass / современный UI | `Skill: swiftui-liquid-glass` + `apple-skills:ios-liquid-glass` |
| тесты (XCTest / Swift Testing) | `Agent: test-author` (+ `apple-skills:swift-testing`) |
| безопасность (Keychain, pinning, PIN) | `Agent: security-auditor` (+ `apple-skills:ios-security`) |
| ревью кода / диффа | `/review` (swift-reviewer + security-auditor параллельно) |
| ошибки сборки xcodebuild | `Agent: ios-build-resolver` |
| дебаг бага | `Skill: ios-debugger-agent` |
| дизайн / HIG | `apple-skills:hig` + `apple-skills:ios-ui-craft` |
| коммит / PR | `compound-engineering:ce-commit-push-pr` |
| крупная задача (фича+тесты+ревью) | проси «**используй workflow**» — оркестрация |

**После компакта:** перечитай эту таблицу.

---

## ДОКТРИНА (нерушимое)

1. **Деньги — только `Decimal`.** Никогда `Double`/`Float` для сумм, балансов, цен,
   комиссий. `Double` для денег = баг (P0 в аудите). Парсинг из JSON — через
   `Decimal(string:)`, не через `Double`.
2. **Никаких секретов в коде/plist/xcconfig.** Токены и ключи — только в
   `Secrets.xcconfig` (он в `.gitignore`) → `Info.plist` через `$(VAR)`. Хук
   `secrets-guard` это блокирует механически.
3. **Никаких заглушек в боевых запросах.** Реальные данные пользователя (KYC, PII,
   паспорт) НИКОГДА не хардкодятся (`"string"`, `"01.01.2000"`). Эндпоинты денег
   (`/transfers`, `/withdrawal`) — отдельный аудит при каждом изменении.
4. **Готово = собирается + тесты зелёные.** Никогда не объявляй задачу завершённой
   без прогона. Хук `verify-before-stop` (G1 build + G2 test) это enforce'ит. Доки
   «✅ COMPLETE» без прогона запрещены.
5. **AI TRIES FIRST.** Прежде чем просить у пользователя ключи/конфиг — посмотри
   `Secrets.xcconfig.template`, `APIConfig.swift`, сгенерируй, и только потом спрашивай.

---

## АРХИТЕКТУРА (MVVM — довести до чистоты)

Проект на **Clean MVVM** (не TCA — это сознательный выбор, не ломаем). Но MVVM
применён непоследовательно — это и чиним:

- **Каждый экран = `View` + `ViewModel: BaseViewModel`.** Во `View` — только UI и
  биндинги. Состояние, валидация, вызовы сервисов, бизнес-логика — в `ViewModel`.
  - ❗ Анти-пример из репо: `SwapScreenView.swift` (32 КБ, ~20 `@State`, вся логика
    `handleContinue()` во вьюхе). Такое выносим в `SwapViewModel`.
  - Не сконвертированы (из `CRYPTO_MVVM_STRUCTURE.md`): Swap, SendCrypto, Invest,
    CryptoHistory, DepositPin, TransferPin — это backlog.
- **Сервисы через протокол + инъекцию, не `.shared` напрямую.** Чтобы ViewModel
  тестировался. Цель: `init(service: TradingServiceProtocol = TradingService.shared)`
  — дефолт-параметр оставляет `.shared`, но позволяет подменить mock в тестах.
- **Слои:** `Core/{Architecture,Network,Services,State,Storage}` · `Features/<F>/<Screen>` ·
  `Components` · `Styles`. Бизнес-логику не держим в `Components`/`View`.
- **`AppState` — не god-object.** Не добавляй туда новый UI-стейт экранов. Авторизацию
  считаем в одном месте (`AppState`), не дублируем в `ContentView`.
- **Concurrency:** перейти на `SWIFT_VERSION = 6.0` поэтапно; общий мутабельный стейт
  (токены в `StorageService`) защищать актором — сейчас два параллельных 401 гоняют
  `handleUnauthorized` и затирают токен (гонка). Используй `swift-concurrency-expert`.

---

## SECURITY (это денежное приложение — планка высокая)

Чек-лист при любом изменении auth/сети/хранилища (агент `security-auditor`):

- [ ] **Certificate pinning** на prod (`back.tezco.uz`) — `URLSessionDelegate` +
      `didReceive challenge`. Сейчас нет → MITM-риск (P0).
- [ ] **PIN: lockout + backoff.** 4 цифры без ограничения попыток = брутфорс.
      Хранить **хеш с солью**, не плейнтекст; сравнивать с задержкой после N попыток.
- [ ] **Биометрия привязана к Keychain.** `SecAccessControl(.biometryCurrentSet)` на
      секретных items — не просто `evaluatePolicy` + closure (сейчас обходится).
- [ ] `kSecAttrAccessibleWhenUnlockedThisDeviceOnly` (есть — хорошо), для самого
      чувствительного — `...AfterFirstUnlockThisDeviceOnly` или Secure Enclave.
- [ ] **ATS строгий**, без `NSAllowsArbitraryLoads` (сейчас ок).
- [ ] Telegram-токен в бинаре вытаскивается из IPA → телеметрию ошибок гнать через
      свой backend, не напрямую в Telegram; чистить PII из тел ошибок.
- [ ] DEBUG-логи (заголовки/тела, `Authorization: Bearer`) не попадают в TestFlight.
- [ ] OWASP MASVS для денежных флоу.

---

## TESTING (сейчас 0 — это P0)

- [ ] Создать **test-таргет** (его нет в `project.pbxproj`). Агент `test-author` поможет.
- [ ] `Core` / `Services` / `ViewModel` — приоритет (бизнес-логика и деньги).
- [ ] Деньги (`Decimal`-арифметика, комиссии, конвертация) — тесты обязательны.
- [ ] Snapshot критичных экранов (light/dark, xxxLarge шрифт) — опционально, потом.
- [ ] CI (`.github/workflows/ios.yml`) гоняет build + test + swiftlint на каждый push.

---

## FRONTEND (SwiftUI — что подтянуть)

- **Одна дизайн-система.** Сейчас параллельно `ModernComponents` + «Glass» и 235
  хардкод `Color(hex:)`. Выбрать одну, остальное удалить. Цвета/шрифты/отступы →
  `Styles/Tokens.swift` (design tokens). Хардкод hex ловит `swift-reviewer`.
- **Большие вьюхи дробить** (`swiftui-view-refactor`): извлекать подвью и ViewModel.
- **`os.Logger` вместо `print()`** (109 шт. в репо).
- **Доступность:** `accessibilityLabel`, touch target ≥ 44pt, Dynamic Type до
  xxxLarge без обрезаний, контраст WCAG AA. Тёмная тема — `/dark-mode-check`.
- **Анимации:** `withAnimation`, `.smooth`/`.snappy`, `matchedGeometryEffect`;
  haptics через `SensoryFeedback` (iOS 17+). Скилл `swiftui-ui-patterns`.

---

## WORKFLOW (как вести задачу)

1. **Triage:** фича / баг / рефактор / дизайн.
2. **Plan:** фича ≥ 2 файлов → `Skill: plan` сначала.
3. **Design first:** визуальное изменение → `apple-skills:hig` + design tokens.
4. **Implement:** крупная/многофайловая → «используй workflow» (оркестрация);
   2–4 независимых куска → параллельные агенты.
5. **Test:** написать/прогнать тесты (G2). `verify-before-stop` ждёт build+test.
6. **Review:** `/review` (swift-reviewer + security-auditor).
7. **Security gate:** если трогали auth/сеть/хранилище → `security-auditor`.
8. **Commit/PR:** `compound-engineering:ce-commit-push-pr`. Внятные сообщения
   (conventional commits), не «some changes».

---

## ЗАПРЕЩЕНО

- `Double` для денег · секреты в коде/plist · хардкод PII в боевых запросах ·
  «готово» без сборки/тестов · доки-самоотчёты «COMPLETE» без прогона ·
  мёртвый код (`*_Redesigned.swift`) в main · `print()` в проде · прямой push в main
  без внятного сообщения.

---

*TEZCO iOS Claude Kit · MVVM · gates G1-G2 · MCP(xcodebuild/sim/github/context7) ·
agents(reviewer/security/build/test) · skills(dimillian+twostraws+apple)*
