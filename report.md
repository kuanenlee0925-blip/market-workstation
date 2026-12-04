# Assignment 4.3 · AI-Assisted Automated Trading and Interaction

**Draft for review.** The application and offline checks are complete. The successful live-provider demonstration and its final video link are pending.

## Implementation

The workstation uses Vue, FastAPI and SQLite on localhost. Yahoo observations feed the candle builder and two configurable SMAs. When an AI-enabled account receives a fresh completed crossover, the application saves the signal, recent candles, observation price and source/receipt times, and the simulated cash and position. The decision API sends that snapshot to the model and expects a buy, sell or hold with a short explanation.

The application validates the response, checks freshness and direction, and checks that balances and pending orders still allow the action. A valid buy on an upward crossover can open a fixed-size position. A valid sell on a downward crossover can close an existing position. A hold, invalid response or unavailable service records a skip. An accepted order waits for a later eligible observation, where the simulator rechecks cash and shares. The account shows the decision, explanation, order or skip, and resulting balances. All trades are simulated. [Design and checks](https://github.com/kuanenlee0925-blip/market-workstation/blob/1dd2bea20eacbd8b9f57b3a1215194238c082b1b/docs/part3-design.md)

The chatbot receives chart metadata and recent bars, observations and summarized simulated accounts and fills. For a chart assessment, its vision tool sends the actual captured PNG with recent bars and rules. Live voice uses WebRTC and provides a read-only snapshot of observations and paper activity when the session starts. [Interaction and context](https://github.com/kuanenlee0925-blip/market-workstation/blob/1dd2bea20eacbd8b9f57b3a1215194238c082b1b/docs/chart-assistant.md)

## Verification and process

The 44 backend tests passed with four existing pandas warnings. The production build and isolated browser checks passed. The source snapshot also passed the backend suite and production build without a private database or credentials. A clean Git checkout of the published application commit passed 44 backend tests and the production build using the existing environment.

In the controlled browser run, SMA2 crossed above SMA3 at 16 versus 13. The fixture model returned BUY. A later $7 observation filled four shares and left $972 from $1,000. The initial test had stopped before the signal candle completed, so it could not find a review. After extending it to the next arrival, it caught missing arguments on the accepted-order branch. The corrected code in [ai_trading.py](https://github.com/kuanenlee0925-blip/market-workstation/blob/1dd2bea20eacbd8b9f57b3a1215194238c082b1b/backend/ai_trading.py) supplies the simulator timing arguments and commits the order with the review. Invalid output, an opposing decision and a provider timeout were verified to skip. A routed audio 503 released the browser microphone and allowed a retry. [Observed results](https://github.com/kuanenlee0925-blip/market-workstation/blob/1dd2bea20eacbd8b9f57b3a1215194238c082b1b/docs/verification.md) · [AI-use disclosure](https://github.com/kuanenlee0925-blip/market-workstation/blob/1dd2bea20eacbd8b9f57b3a1215194238c082b1b/AI-USE.md)

The real OpenAI Responses request returned HTTP 429 with `credit_balance_exhausted`. A real Realtime WebRTC offer also got HTTP 429 from OpenAI. Successful live model outputs and a two-way voice exchange remain unverified. The reviewed strategy is long-only and uses zero-fee simulated fills. Delayed or sparse observations can lead to skips. Voice context is a snapshot taken at session start.

## Repository and video

- [GitHub repository](https://github.com/kuanenlee0925-blip/market-workstation). Application commit [1dd2bea20eacbd8b9f57b3a1215194238c082b1b](https://github.com/kuanenlee0925-blip/market-workstation/commit/1dd2bea20eacbd8b9f57b3a1215194238c082b1b). The repository is public.
- [Offline browser check, 38.84 seconds](https://github.com/kuanenlee0925-blip/market-workstation/blob/1dd2bea20eacbd8b9f57b3a1215194238c082b1b/docs/part3-offline-check.webm). This recording uses synthetic market arrivals and controlled decision, chat and vision responses. It shows a voice setup failure. The accessible combined live demonstration and process recording is pending successful provider access.
