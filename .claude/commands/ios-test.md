---
description: Создать/прогнать тесты. Если test-таргета нет — завести его (через test-author).
---

Цель — реальные зелёные тесты (сейчас в проекте 0 — это P0).

1. Проверь, есть ли test-таргет (`*Tests` в `tezco_ios.xcodeproj`).
2. Если нет — позови агента `test-author`: завести `tezco_iosTests` и написать первые тесты.
   Приоритет: деньги (`Decimal(string:)`, арифметика) → сервисы/`APIError`/refresh-токен → ViewModel.
3. Прогон: `xcodebuild test -project tezco_ios.xcodeproj -scheme tezco_ios -destination 'platform=iOS Simulator,name=iPhone 16' -quiet`.
4. Покажи pass/fail и покрытие ключевых модулей. Падающие тесты не мьютить — чинить код или тест.

$ARGUMENTS — имя конкретного модуля/таргета для фокуса, если передано.
