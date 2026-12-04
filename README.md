# Market Workstation — Parts 1 and 2

A localhost Vue + FastAPI + SQLite workstation with Yahoo streaming, candlesticks and volume, recorded replay, higher timeframes and source transparency. The student's dark terminal design is retained. Part 1 covers supplied prompts 01–09 (including 07A). Part 2 adds indicators, simulated accounts and historical backtesting; see docs/part2-design.md. The separately built read-only AI assistant has offline checks and a credit-blocked live attempt; later automated AI trading/voice remain reference only. No real orders are placed.

Repository: https://github.com/kuanenlee0925-blip/market-workstation (public).

## Structure

```text
backend/              FastAPI routes, Yahoo lifecycle, SQLite, candles and tests
  data/               Labeled synthetic CSV fixture
frontend/             Vue terminal dashboard, chart adapter and browser tests
scripts/              SmokeTest and bounded Yahoo diagnostic
docs/                 Design pipeline, verification and curated evidence
prompts/              Preserved supplied prompt files and sample data
handoffs/             Resume instructions and current project state
AGENTS.md             Standing project instructions
AI-USE.md             Tool/model disclosure
report.md             Canvas Part 1 report
```

## Environment and dependencies

Use the existing Python environment; do not create/recreate a virtual environment by default. This computer uses `.venv\Scripts\python.exe` (Python 3.14.7), Node 24.20.0 and npm. CI uses Python 3.12 and Node 22. Vite requires Node 20.19+ or 22.12+; a modern Chromium browser is needed for chart testing.

Backend dependencies are in `backend/requirements.txt`; `requirements-lock.txt` records the observed local environment. The frontend manifest and npm lockfile are in `frontend/`. The student approved adding exchange-calendars 4.x to the existing environment for sessions/holidays/DST/early closes. All other tools used here were already installed. For a different computer, select a suitable Python interpreter, inspect existing packages, and approve installation into that interpreter before running `python -m pip install -r backend/requirements.txt`, `npm.cmd ci` in frontend, or downloading a Playwright browser with `npx.cmd playwright install chromium`.

## Start and stop

From the project root on this configured Windows computer:

```powershell
cd frontend
npm.cmd run build
cd ..
.\.venv\Scripts\python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000. Stop with Ctrl+C in the server terminal. Localhost needs its backend running; restart it after a computer restart. SQLite automatically initializes/migrates `market.sqlite` in the working directory. No Yahoo login or API key is needed. `MARKET_DB` overrides the database path. Existing observations are preserved, and local `market.pre-prompts-*.sqlite` backups are ignored by Git.

For offline replay, set `$env:FEED_ENABLED='0'` before starting; set it back to `'1'` for normal Yahoo startup. Alternatively use Disconnect Yahoo / Reconnect Yahoo in the source panel. Disconnect closes Yahoo while leaving browser connections and replay usable. Never enable `MARKET_TEST_MODE` for ordinary use; it adds isolated-fixture ingestion routes solely for SmokeTest.

For development run `npm.cmd run dev` in frontend in a second terminal, then open http://127.0.0.1:5173. Vite proxies `/api` and `/ws` to the backend; `MARKET_API_URL` overrides the backend address for isolated tests. Direct and proxied `/api/health` must return identical JSON; the proxy fails when FastAPI stops and recovers after restart.

## Dashboard workflow

1. Choose AAPL, MSFT, SPY, BTC-USD, NVDA (NVIDIA), or TSM (TSMC's U.S.-listed shares) from the watchlist or symbol selector. Stock candles use regular US equity sessions; out-of-session quotes are saved but excluded from these candles. BTC-USD uses UTC days. TSM is the NYSE-listed ADS, not the Taiwan-listed 2330 shares.
2. Choose 1m, 5m, 15m, 1h or 1d. Larger bars derive from the same available one-minute records. The source, data age, feed status, provisional state and minute coverage stay visible.
3. Hover the chart or use Inspect candle to read its UTC timestamp, OHLC and volume. Unknown volume is shown as Unknown, not zero.
4. Enter an optional UTC range (start inclusive, end exclusive), then Apply range. Select Replay stored to reveal the recorded arrivals one per second. Its sequence, source time and receipt time are displayed. Replay is read-only and works with Yahoo disconnected. Repeat Replay stored to restart; Live feed returns to the current feed view. Clear range removes the filter.
5. CSV sample displays three labeled synthetic AAPL minutes from November 9, 2026. It writes no sample rows to the live database. In 5m view the sample is O100/H105/L99/C104/V3550 with coverage 3/5. It is not live evidence.

`GET /api/history` serves that six-field synthetic sample by default. Use `?source=recorded&symbol=AAPL&interval=5m&with_metadata=true` for recorded history and separate completion/coverage metadata. See [design-pipeline.md](docs/design-pipeline.md) for the schema, identity assumptions, session rules and replay boundaries.

## Checks

```powershell
.\.venv\Scripts\python -m pytest backend -q
cd frontend
npm.cmd run build
cd ..
.\.venv\Scripts\python scripts/smoke_test.py
```

SmokeTest starts backend and Vue on unused ports, uses an isolated temporary database with labeled deterministic events, opens real Chromium, and tests CSV, timeframes, candle inspection, live/replay transport, repeat replay without database changes, validation, source controls, mobile layout, frontend-proxy failure/recovery and persisted rows after restart. It exits nonzero on failure and cleans up its owned services/database. It does not edit source or install packages. Run it twice for clean-account reproducibility. CI runs the same command without Yahoo or provider credentials.

Real Yahoo is checked separately:

```powershell
.\.venv\Scripts\python scripts/check_yahoo.py --symbol BTC-USD --timeout 15
cd frontend
$env:LIVE_TEST='1'
npx.cmd playwright test --grep 'optional Yahoo'
```

The browser live check needs the ordinary application running on port 8000. It requires a new receipt after the test starts, compares the chart price with saved data, deliberately disconnects Yahoo while the browser remains connected, replays, and reconnects. A quiet/unavailable source can make this check fail; no synthetic fallback is substituted.

## Submission and limitations

The current [report.md](report.md) is the Part 2 submission report. Student review approved publication; it identifies application commit07756dab80de868227d22efbec2780c60651c1fa. The public video was retrieved without authentication, matched its SHA-256 and loaded in a clean Chromium session. The earlier [Part 1 report](docs/report-part1-archive.md) and its videos are preserved as historical evidence. Upload only the finalized report.md for the relevant Canvas part; do not upload code or ZIPs.

See [current verification](docs/verification.md), [evidence](docs/evidence.md), [design](docs/design-pipeline.md), and [AI disclosure](AI-USE.md). Quotes are sampled; volume/coverage is not exchange-certified. Recording remains unbounded and aggregation is intended for a small local demonstration. The calendar covers 2000–2035; unsupported/out-of-session equity observations are kept in SQLite but do not form regular-session candles.

## References

- [yfinance streaming](https://ranaroussi.github.io/yfinance/reference/yfinance.websocket.html) and [usage terms](https://pypi.org/project/yfinance/): independent of Yahoo; research/educational and personal-use data limitations apply.
- [exchange-calendars](https://github.com/gerrymanoim/exchange_calendars): regular sessions, holidays, early closes and DST.
- [Lightweight Charts](https://tradingview.github.io/lightweight-charts/docs), by TradingView, Inc. https://www.tradingview.com/. Chart logo and attribution link are retained.

## Part 2 in progress

The chart now has initial short and long SMA controls, calculated in Python over completed candles in the current selected view. Warm-up values are unavailable and confirmed crossovers are marked. Applying settings during replay restarts that replay. A selected range starts calculation at its first displayed candle, so earlier candles are not used for warm-up. The seven-close reference and both arrows have now been checked in the browser; see verification.md. Named indicator instances, simulated accounts and historical backtesting are implemented; see the current Part 2 design and verification sections below.

Named indicator work has started: SMA and rolling range instances can be added from the sidebar and are stored in SQLite. Values use completed candles, price units, and the selected view. The paired SMA now uses the same indicator calculation interface. Named-indicator fixtures have API checks; Part 2 browser coverage focuses on required SMA, account and backtesting features.

## Chart assistant setup

A read-only chart assistant is implemented below the chart, with rule lookup, captured-chart assessment, expandable tool results and New chat. Set a private `OPENAI_API_KEY` in `.env` using `.env.example`, then restart the backend. See [chart-assistant.md](docs/chart-assistant.md). Controlled offline checks passed. Live text, chart vision, trading review and two-way audio were verified after API billing was restored. Existing Part 1 Yahoo and replay behavior remain available.

## Part 4.3 · AI-assisted simulation and voice

- Create a paper account from the **Live feed** view and select **Enable AI strategy**. Each fresh completed crossover can ask the configured model for a decision. **AI reviews** shows the SMA values, timestamps, model explanation, and order ID or skip reason. Follow the ID in the orders and fills tables and check the account metrics above. **Pause AI strategy** cancels pending AI orders. Historical replay and the SMA-only backtest remain available.
- In **Chart assistant**, ask about recent simulated activity or ask it to assess the displayed chart. Open **Captured chart** and **Tool calls** to inspect the image and the vision result.
- From localhost, select **Start live voice**, grant microphone permission, and ask about the selected symbol's recent observations or paper activity. Select **End voice** to release the microphone. Audio and chart/chat data go to OpenAI when these features are used. Review [the Part 4.3 design and testing guide](docs/part3-design.md).

Use the model settings in `.env.example` and an API project with credits and access to the configured models. Existing `.env` files may still specify an older chat model. Set `OPENAI_CHAT_MODEL` explicitly to use the documented default. Stop automated review by pausing the AI strategy for each enabled paper account. Keep FastAPI bound to loopback.


## Part 2 operation and submission

Use SMA reference (clearly synthetic) with windows2/3 to inspect the supplied crossover example. The Simulation and backtesting panel below the chart creates separate saved accounts/runs, accepts manual paper orders in Live feed view, enables the SMA strategy on new arrivals and runs backtests over receipt-time ranges. Saved account/run reopens history after refresh. Default1000 cash/4shares is suited to the synthetic reference; recorded BTC examples need enough cash for whole shares (the recorded demo uses100000/1share). No real orders or AI credits are involved. See [Part 2 design](docs/part2-design.md).

The current report.md is the Part 2 submission report; the prior Part 1 report is preserved in docs/report-part1-archive.md. The 51.84-second docs/part2-demo-2026-11-18.webm is an automated browser recording of labeled synthetic checks and a recorded-Yahoo historical backtest. It does not claim new live provider observations. The reviewed version is published; see report.md for its application commit and verified public video links.

Company/fund/asset logos are now bundled locally for all six watchlist instruments and displayed in the ticker, watchlist and chart heading. See frontend/src/assets/logos/README.md for image sources. The development frontend can be opened at http://127.0.0.1:5173 while its backend remains on8000. A November30 verification found production-page/live-connection timeouts under the current local workload; see docs/verification.md rather than assuming the local production connection is healthy from a successful fixture test.
