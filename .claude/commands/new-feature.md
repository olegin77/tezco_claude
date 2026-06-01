---
description: Скаффолд новой фичи по чистому MVVM (View + ViewModel + сервис через протокол).
---

Создай новую фичу по эталону TEZCO MVVM (не повторяй ошибку «вся логика во View»):

1. `Features/<Feature>/<Screen>View.swift` — только UI и биндинги к `@StateObject vm`.
2. `Features/<Feature>/<Screen>ViewModel.swift` — `final class <Screen>ViewModel: BaseViewModel`,
   состояние + валидация + бизнес-логика; вызовы сервисов через `runWithState { }`.
3. Сервис — через протокол + инъекция: `init(service: SomeServiceProtocol = SomeService.shared)`.
4. Деньги — `Decimal`, парсинг из API — `Decimal(string:)`. UZS — целое (тийин).
5. Цвета/шрифты/отступы — из `Styles/Tokens.swift` (бренд Orange `#FF6B2B` / Blue `#0099CC`, dark).
6. Доступность: `accessibilityLabel`, touch target ≥ 44pt, Dynamic Type, тёмная тема.
7. Сразу напиши тест на ViewModel (`test-author`) и прогони `/ios-build`.

Опирайся на скиллы `swiftui-pro`, `swiftui-ui-patterns`. $ARGUMENTS — имя фичи/экрана.
