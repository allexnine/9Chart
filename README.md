# 9Chart — Desktop Technical Analysis Terminal for Windows

<p align="left">
  <strong>Language:</strong>
  <a href="#-english">🇺🇸 English</a> |
  <a href="#-русский">🇷🇺 Русский</a>
</p>

---

## 🇺🇸 English

**9Chart** is a lightweight (~18 MB) standalone desktop technical analysis terminal for Windows. Designed as a fast, distraction-free alternative to web-based charting platforms — works out of the box with no registration, cloud accounts, VPN, or paid subscriptions.

> ⚠️ **Project Status:** Public Beta (**v1.1**). Built as an independent community-driven project. Bug reports, feedback, and feature requests are welcome in [Issues](../../issues) or via Telegram: **[@logbook_9](https://t.me/logbook_9)**.

### 🆕 What's New in v1.1
* **Multi-Chart Layouts (up to 4 panes per tab):** Switch between 1, 2, 3, or 4-chart grids from the top toolbar, highlight the active pane, and optionally sync symbols, timeframes, and scrolling across panes.
* **US Market Integration (NYSE / NASDAQ):** Search for US stocks, ETFs, and indices (`AAPL`, `NVDA`, `TSLA`, `SPY`, `QQQ`, `^GSPC`, `^NDX`, etc.), live watchlist quotes, full daily/weekly history from IPO, pre-market/post-market price markers, and a built-in caching relay (`yf-relay`) for stable access from Russia without a VPN.
* **Russian Federal Loan Bonds (OFZ / TQOB):** Search by name and ticker (`ОФЗ 26238`, `SU26238RMFS4`, etc.), live watchlist quotes, and full timeframe charts (including BCS API support).
* **TradingView Watchlist Import & Export (`.txt`):** 1-click import of TradingView watchlists preserving sections and exchanges, native Windows file export, and instant batch quote loading.
* **Built-in GitHub Auto-Updater:** Version indicator in the bottom-right sidebar notifies you of new releases and updates the app in 1 click while keeping all settings, drawings, and tokens intact.
* **Stability & Data Fixes:** Seamless historical data loading without session gaps, expanded deep-history sync (up to 15,000 bars per pass), fixed `MINSTEP` price scale calculation for FORTS futures, and enhanced BCS API token handling.

### 🚀 Key Features
* **Out-of-the-Box Market Data (No Registration / No VPN):**
  * **Crypto 24/7 Real-Time:** Spot & futures charts from Bybit, Binance, and Coinbase with zero latency and no API keys required.
  * **Moscow Exchange (MOEX / FORTS / OFZ):** Stocks, futures, federal loan bonds (`TQOB`), and indices (`IMOEX`, `IMOEX2`, `RTSI`, `RGBI`, etc.) via free MOEX ISS feed (15-min delay) or **real-time** via local read-only API tokens (Finam, BCS, T-Investments).
  * **US Stock Market (NYSE / NASDAQ):** Stocks, ETFs, and indices with extended hours (`Pre` / `Post`) markers and deep historical data.
* **Unlimited Technical Analysis Tools:**
  * Multi-chart grid layouts (1 to 4 charts) with optional cross-pane synchronization and unlimited tabs.
  * Unlimited technical indicators, custom templates, custom timeframes, and color-coded Watchlists with `.txt` import/export.
  * Drawing tools (levels, trendlines, Fibonacci retracement, zones, etc.).
  * Local price alerts with sound notifications (one-click creation on the price scale) and keyboard shortcuts.
* **Local Storage, Portable Mode & Auto-Update:**
  * **Standard version:** All drawings, levels, and settings are stored locally in `%APPDATA%\9Chart` and persist across updates.
  * **Portable version:** Fully self-contained — all configs and chart markups are saved in a folder next to the executable.

### 📥 Download 9Chart v1.1
Get the latest builds from **[Releases](../../releases)**:
* `9Chart_v1.1_by_allexnine_Win64.zip` — Standard Windows 10/11 (x64) build.
* `9Chart_v1.1_by_allexnine_Win64_Portable.zip` — Portable build (no installation required).

### 🔐 A Few Words About Security
Since the application is distributed as a standalone executable from an independent developer, questions about security are completely natural — especially when connecting broker API tokens:

* **VirusTotal.** All major antivirus engines (Kaspersky, Microsoft Defender, Dr.Web, ESET, and 60+ others) confirm the file is clean. Occasional 1–2 flags are a standard false-positive reaction from heuristic/AI scanners to a fresh archive without a paid commercial EV Code Signing certificate.
* **Windows SmartScreen Warning.** On first launch, Windows may display a blue *"Windows protected your PC"* prompt. Click **"More info" → "Run anyway"** to launch the app.
* **API Token Security.** 9Chart has no backend server collecting user data — all settings and keys are stored strictly locally on your PC. When generating a broker API token (Finam, BCS, T-Investments), always select **Read-Only** permissions (no trading or withdrawal rights).
* **Test Without Any Keys.** Real-time crypto charts, US stocks, and Moscow Exchange quotes (via MOEX ISS with a 15-min delay) work out of the box without registration or credentials.

---

## 🇷🇺 Русский

**9Chart** — лёгкий (~18 МБ) автономный десктопный терминал для технического анализа финансовых рынков для Windows. Работает «из коробки» без регистрации, облачных аккаунтов, VPN и платных подписок.

> ⚠️ **Статус проекта:** публичная тестовая версия (**v1.1**). Проект развивается на энтузиазме. Буду рад баг-репортам, отзывам и идеям во вкладке [Issues](../../issues) или в Telegram-канале автора: **[Бортовой журнал №9](https://t.me/logbook_9)**.

### 📸 Скриншоты интерфейса
<img width="2221" height="1353" alt="скрин1" src="https://github.com/user-attachments/assets/647d3db9-f159-420a-8539-d416bf385fcb" />
<img width="1588" height="967" alt="image" src="https://github.com/user-attachments/assets/ab83f9d4-f007-47cf-8f97-2108c895fcc9" />
<img width="2218" height="1346" alt="скрин3" src="https://github.com/user-attachments/assets/50839619-3fed-44ff-bc2f-0a29c142a30a" />
<img width="2224" height="1343" alt="скрин4" src="https://github.com/user-attachments/assets/5023dfb5-3775-478c-971a-0312a3ee0b5e" />
<img width="1587" height="964" alt="9chart_screen2" src="https://github.com/user-attachments/assets/f27a8990-d41a-4a7f-b181-0ad1c0981765" />
<img width="1588" height="961" alt="9chart_screen1" src="https://github.com/user-attachments/assets/7f5dc445-2489-4d80-8858-44e010bc8786" />


### 🆕 Что нового в версии 1.1
* **Режим мульти-графиков (до 4 окон на одной вкладке):** выбор сеток (1, 2, 3 или 4 графика) прямо из верхней панели, подсветка активного окна синей рамкой и опциональная синхронизация тикера, таймфрейма и скролла между окнами.
* **Подключён рынок США (NYSE / NASDAQ):** поиск по акциям, ETF и индексам (`AAPL`, `NVDA`, `TSLA`, `SPY`, `QQQ`, `^GSPC`, `^NDX` и др.), живые котировки в вотчлисте, полная дневная/недельная история с первого дня IPO, нативные метки премаркета и постмаркета на шкале цен и встроенный кэширующий ретранслятор (`yf-relay`) для стабильной работы из РФ без VPN.
* **Облигации федерального займа (ОФЗ / TQOB):** поиск по названию и тикеру (`ОФЗ 26238`, `SU26238RMFS4` и др.), котировки в вотчлисте и графики по всем таймфреймам (включая работу через API-токен БКС).
* **Импорт и экспорт списков котировок (`.txt`):** перенос вотчлистов из TradingView в 1 клик с сохранением разделов и бирж, экспорт через системный диалог Windows и мгновенная массовая подгрузка котировок.
* **Встроенная система автообновления с GitHub Releases:** индикатор текущей версии в правом нижнем углу боковой панели загорается зелёным при выходе новой версии и позволяет обновиться в 1 клик с сохранением всех настроек, графиков и токенов.
* **Улучшения и исправления:** устранены разрывы (гэпы) исторических данных после перерывов между сессиями, увеличена глубина загрузки истории (до 15 000 баров за проход), исправлен расчёт шага цены (`MINSTEP`) для фьючерсов FORTS и ускорена работа с API-токеном БКС.

### 🚀 Ключевые возможности
* **Работа «из коробки» без регистрации и VPN:**
  * **Криптовалюты 24/7 в реальном времени:** спот и фьючерсы Bybit, Binance, Coinbase без API-ключей.
  * **Московская биржа (MOEX / FORTS / ОФЗ):** акции, фьючерсы, облигации (`TQOB`) и индексы (`IMOEX`, `IMOEX2`, `RTSI`, `RGBI` и др.) бесплатно через публичный шлюз MOEX ISS (с задержкой 15 минут).
  * **Фондовый рынок США (NYSE / NASDAQ):** акции, ETF и индексы с отображением расширенных сессий (`Пре` / `Пост`) и глубокой историей.
* **Реалтайм-котировки Мосбиржи (без задержек):**
  * Подключение по **read-only (только чтение)** API-токену российских брокеров: **Финам, БКС, Т-Инвестиции**.
  * Токен используется исключительно для чтения графиков (выставление заявок технически отсутствует) и хранится только локально на вашем ПК.
* **Инструменты теханализа без искусственных лимитов:**
  * Режим мульти-графиков (от 1 до 4 окон на вкладке) с синхронизацией и неограниченное количество вкладок.
  * Неограниченное количество индикаторов, пользовательских шаблонов и нестандартных таймфреймов.
  * Графические инструменты (уровни, трендовые, сетка Фибоначчи, зоны и др.).
  * Списки наблюдения (Watchlist) с цветовыми флагами, импортом из TradingView и экспортом в `.txt`.
  * Локальные ценовые оповещения (алерты) со звуковым сигналом (установка кликом по шкале цен) и навигация горячими клавишами.
* **Два формата на выбор (Standard и Portable) + автообновление:**
  * **Стандартная версия:** все настройки, шаблоны и разметка хранятся в `%APPDATA%\9Chart` и сохраняются при обновлении.
  * **Portable-версия:** полностью портативный режим — все конфиги и база рисунков сохраняются в папку рядом с исполняемым файлом.

### 📥 Скачать 9Chart v1.1
Актуальные сборки доступны в разделе **[Releases](../../releases)**:
* `9Chart_v1.1_by_allexnine_Win64.zip` — стандартная версия для Windows 10/11 (x64).
* `9Chart_v1.1_by_allexnine_Win64_Portable.zip` — портативная версия (не требует установки).

### 🔐 Несколько слов о безопасности
Поскольку программа распространяется в виде обычного исполняемого файла от независимого разработчика, у многих закономерно возникнет вопрос безопасности — особенно когда речь идёт о подключении API-токенов брокеров. Расскажу детально:

