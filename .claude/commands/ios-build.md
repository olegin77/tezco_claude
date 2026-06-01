---
description: Собрать iOS-проект и показать ошибки (generic destination, без подписи).
---

Собери проект и доведи до зелёной сборки:

1. `xcodebuild build -project tezco_ios.xcodeproj -scheme tezco_ios -destination 'generic/platform=iOS' CODE_SIGNING_ALLOWED=NO -quiet` (или через XcodeBuildMCP, если подключён).
2. Если есть ошибки — передай их агенту `ios-build-resolver` для минимального фикса, пересобери.
3. Покажи итог: ✅ собрано / 🛑 первая нерешённая ошибка с `file:line`.

$ARGUMENTS — доп. флаги/конфигурация (например `PRODUCTION`), если переданы.
