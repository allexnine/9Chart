# 9Chart — Desktop Technical Analysis Terminal for Windows

<p align="left">
  <strong>Language:</strong>
  <a href="#-english">🇺🇸 English</a> |
  <a href="#-русский">🇷🇺 Русский</a>
</p>

---

## 🇺🇸 English

**9Chart** is a lightweight (~18 MB) standalone desktop technical analysis terminal for Windows. Designed as a fast, distraction-free alternative to web-based charting platforms — works out of the box with no registration, cloud accounts, VPN, or paid subscriptions.

> ⚠️ **Project Status:** Public Beta (**v1.0**). Built as an independent community-driven project. Bug reports, feedback, and feature requests are welcome in [Issues](../../issues) or via Telegram: **[@logbook_9](https://t.me/logbook_9)**.

### 🚀 Key Features (v1.0)
* **Out-of-the-Box Market Data (No Registration / No VPN):**
  * **Crypto 24/7 Real-Time:** Spot & futures charts from Bybit, Binance, and Coinbase with zero latency and no API keys required.
  * **Moscow Exchange (MOEX / FORTS):** Stocks, futures, and indices (`IMOEX`, `IMOEX2`, `RTSI`, `RGBI`, etc.) via free MOEX ISS feed (15-min delay) or **real-time** via local read-only API tokens (Finam, BCS, T-Investments).
* **Unlimited Technical Analysis Tools:**
  * Unlimited chart tabs, technical indicators, custom templates, and color-coded Watchlists.
  * Drawing tools (levels, trendlines, Fibonacci retracement, zones, etc.).
  * Local price alerts with sound notifications (one-click creation on the price scale) and keyboard shortcuts.
* **Local Storage & Portable Mode:**
  * **Standard version:** All drawings, levels, and settings are stored locally in `%APPDATA%\9Chart` and persist across `.exe` updates.
  * **Portable version:** Fully self-contained — all configs and chart markups are saved in a folder next to the executable.

### 📥 Download 9Chart v1.0
Get the latest builds from **[Releases](../../releases)**:
* `9Chart_v1.0_by_allexnine_Win64.zip` — Standard Windows 10/11 (x64) build.
* `9Chart_v1.0_by_allexnine_Win64_Portable.zip` — Portable build (no installation required).

### 🔐 A Few Words About Security
Since the application is distributed as a standalone executable from an independent developer, questions about security are completely natural — especially when connecting broker API tokens:

* **VirusTotal (2/64).** All major antivirus engines (Kaspersky, Microsoft Defender, Dr.Web, ESET, and 60 others) confirm the file is clean. The two flags are a standard false-positive reaction from heuristic/AI scanners to a fresh archive without a paid commercial EV Code Signing certificate.
* **Windows SmartScreen Warning.** On first launch, Windows may display a blue *"Windows protected your PC"* prompt. Click **"More info" → "Run anyway"** to launch the app.
* **API Token Security.** 9Chart has no backend server collecting user data — all settings and keys are stored strictly locally on your PC. When generating a broker API token (Finam, BCS, T-Investments), always select **Read-Only** permissions (no trading or withdrawal rights).
* **Test Without Any Keys.** Real-time crypto charts and Moscow Exchange quotes (via MOEX ISS with a 15-min delay) work out of the box without registration or credentials.

---

## 🇷🇺 Русский

**9Chart** — лёгкий (~18 МБ) автономный десктопный терминал для технического анализа финансовых рынков для Windows. Работает «из коробки» без регистрации, облачных аккаунтов, VPN и платных подписок.

> ⚠️ **Статус проекта:** публичная тестовая версия (**v1.0**). Проект развивается на энтузиазме. Буду рад баг-репортам, отзывам и идеям во вкладке [Issues](../../issues) или в Telegram-канале автора: **[Бортовой журнал №9](https://t.me/logbook_9)**.

### 📸 Скриншоты интерфейса
<img width="2221" height="1353" alt="скрин1" src="https://github.com/user-attachments/assets/647d3db9-f159-420a-8539-d416bf385fcb" />
<img width="2216" height="1354" alt="скрин2" src="https://github.com/user-attachments/assets/2d62a7f9-f0c0-4eaf-a592-ff9dc328c1d0" />
<img width="2218" height="1346" alt="скрин3" src="https://github.com/user-attachments/assets/50839619-3fed-44ff-bc2f-0a29c142a30a" />
<img width="2224" height="1343" alt="скрин4" src="https://github.com/user-attachments/assets/5023dfb5-3775-478c-971a-0312a3ee0b5e" />


### 🚀 Ключевые возможности (v1.0)
* **Работа «из коробки» без регистрации и VPN:**
  * **Криптовалюты 24/7 в реальном времени:** спот и фьючерсы Bybit, Binance, Coinbase без API-ключей.
  * **Московская биржа (MOEX / FORTS):** акции, фьючерсы и индексы (`IMOEX`, `IMOEX2`, `RTSI`, `RGBI` и др.) бесплатно через публичный шлюз MOEX ISS (с задержкой 15 минут).
* **Реалтайм-котировки Мосбиржи (без задержек):**
  * Подключение по **read-only (только чтение)** API-токену российских брокеров: **Финам, БКС, Т-Инвестиции**.
  * Токен используется исключительно для чтения графиков (выставление заявок технически отсутствует) и хранится только локально на вашем ПК.
* **Инструменты теханализа без искусственных лимитов:**
  * Неограниченное количество вкладок с графиками, индикаторов и пользовательских шаблонов.
  * Графические инструменты (уровни, трендовые, сетка Фибоначчи, зоны и др.).
  * Списки наблюдения (Watchlist) с цветовыми флагами.
  * Локальные ценовые оповещения (алерты) со звуковым сигналом (установка кликом по шкале цен) и навигация горячими клавишами.
* **Два формата на выбор (Standard и Portable):**
  * **Стандартная версия:** все настройки, шаблоны и разметка хранятся в `%APPDATA%\9Chart` и не теряются при обновлении `.exe`.
  * **Portable-версия:** полностью портативный режим — все конфиги и база рисунков сохраняются в папку рядом с исполняемым файлом.

### 📥 Скачать 9Chart v1.0
Актуальные сборки доступны в разделе **[Releases](../../releases)**:
* `9Chart_v1.0_by_allexnine_Win64.zip` — стандартная версия для Windows 10/11 (x64).
* `9Chart_v1.0_by_allexnine_Win64_Portable.zip` — портативная версия (не требует установки).

### 🔐 Несколько слов о безопасности
Поскольку программа распространяется в виде обычного исполняемого файла от независимого разработчика, у многих закономерно возникнет вопрос безопасности — особенно когда речь идёт о подключении API-токенов брокеров. Расскажу детально:

* **VirusTotal (2/64).** Все основные антивирусы (Kaspersky, Microsoft Defender, Dr.Web, ESET и ещё 60 движков) показывают, что файл чистый. Два срабатывания — это стандартная реакция нейросетевой эвристики на свежий архив без платной цифровой подписи разработчика (сертификат EV Code Signing стоит несколько сотен долларов в год, для бесплатного проекта на старте в нём нет смысла).
* **Предупреждение Windows SmartScreen.** При первом запуске Windows может показать синее окно *«Система Windows защитила ваш компьютер»*. Это стандартная реакция системы на любое новое приложение без цифровой подписи. Чтобы запустить программу, нажмите **«Подробнее» → «Выполнить в любом случае»**.
* **Безопасность API-токенов.** Программа не имеет собственного бэкенда для сбора данных пользователей — все настройки и ключи хранятся исключительно локально на вашем компьютере. При выпуске токена у брокера (Финам, БКС, Т-Инвестиции) обязательно выставляйте права **только на чтение (Read-only)**, без доступа к торговым операциям и выводу средств.
* **Можно протестировать без всяких ключей.** Для знакомства с программой вводить токены вообще не обязательно: графики криптовалют и котировки Московской биржи (через MOEX ISS с 15-минутной задержкой) работают сразу «из коробки» без регистрации и ввода каких-либо данных.

### 🔑 Короткие инструкции по выпуску API-токенов (реалтайм MOEX)

Для получения котировок Московской биржи без 15-минутной задержки подключите read-only токен вашего брокера в настройках **9Chart**. Нажмите на вашего брокера ниже, чтобы открыть пошаговую инструкцию:

<details>
<summary><strong>БКС Мир инвестиций</strong></summary>

*Токен БКС выпускается только через веб-версию личного кабинета.*

1. Откройте веб-версию личного кабинета БКС.
2. Перейдите в раздел **«Профиль»**.
3. Выберите нужный брокерский счёт.
4. Откройте **«О счёте» → «Токены API»**.
5. Выпустите токен с правами **«Только чтение»**.
6. Сразу сохраните сгенерированный ключ и добавьте его в настройки подключения БКС в **9Chart**.

> **Срок действия:** постоянный refresh-токен действует **90 суток** (access-токен обновляется автоматически каждые 24 часа при авторизации).
</details>

<details>
<summary><strong>Т-Инвестиции (Т-Банк)</strong></summary>

1. Войдите в веб-версию личного кабинета Т-Инвестиций.
2. Откройте раздел **«Настройки»**.
3. Прокрутите страницу до блока **«Токены T-Bank Invest API»** и нажмите **«Создать токен»**.
4. Выберите тип доступа **Read-only** — только чтение данных без выставления торговых поручений.
5. Подтвердите создание, сразу скопируйте токен (он отображается на экране **только один раз**) и добавьте ключ в настройки **9Chart**.

> **Важные нюансы:**
> * После выпуска токен необходимо впервые использовать в течение **7 дней**, иначе он может быть отозван.
> * Срок жизни токена — **3 месяца** с даты последнего использования (при регулярном запуске терминала перевыпускать ключ не нужно).
> * Для выпуска может потребоваться символьный пароль от личного кабинета (зависит от настроек аккаунта Т-Банка).
</details>

<details>
<summary><strong>Финам (Finam Trade API)</strong></summary>

1. Перейдите на официальный портал выпуска токенов: [api.finam.ru/tokens](https://api.finam.ru/tokens/).
2. Авторизуйтесь в личном кабинете и выберите брокерский счёт.
3. Укажите название токена (например, `9Chart`) и выберите режим доступа только для чтения котировок (**«Просмотр»**).
4. Укажите желаемую дату окончания действия токена и нажмите **«Создать»**.
5. Сразу скопируйте сгенерированный `secret`-токен (он показывается **только один раз**) и сохраните его в настройках подключения Финам в **9Chart**.
</details>

> ⚠️ **Важно:** для всех брокеров используйте отдельные токены с минимально необходимыми правами (только чтение). Не передавайте их третьим лицам и не публикуйте в открытом доступе.

---

### 👤 Author & Links / Автор и контакты
* **Developer / Разработчик:** `allexnine`
* **Telegram Channel / Канал проекта и личный торговый:** [t.me/logbook_9](https://t.me/logbook_9)
* **Bug Reports & Feature Requests:** [GitHub Issues](../../issues)
