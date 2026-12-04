# Part 4.3 design

## Observation to simulated fill

The Yahoo stream, SQLite arrival sequence, candle builder and completed-candle SMA logic are shared with Parts 1 and 2. The visible chart SMA windows and the paper account's strategy windows can be configured separately. Set them to the same values to follow a crossover on both displays.

1. Enabling AI switches the account from the ordinary SMA strategy to AI review. `Paper.process` captures each confirmed crossover and its arrival-prefix context in the same SQLite transaction as the paper cursor. `ai_reviews` has a unique account/candle key. Its context stores up to 12 candles through the signal, both SMA values/windows, crossover direction, the triggering observation's price/sequence/source/receipt times, and cash, shares, average cost, realized P&L and configured size.
2. The background reviewer and `POST /api/paper/accounts/{id}/decision` share the `Reviews.next` path. There is one in-flight review per account in the local FastAPI process. The endpoint processes the oldest pending crossover when available and returns the result with the account view. The provider receives the frozen context and returns a structured `buy`, `sell` or `hold` with an explanation. The provider has no order tools.
3. Before and after the provider call, code checks that the strategy remains enabled, the arrival was eligible and received after enablement, the source observation and candle end are within the freshness window, no newer crossover or subsequent correction exists, and the account and pending-order state still permit action. Local schema validation rejects incomplete, refused, malformed or whitespace-only outputs. Buy requires a flat account, an up crossover and sufficient cash at the latest observation. Sell requires an existing position and a down crossover and maps to closing the position. Hold, veto and service failure persist a skip reason.
4. An approved review and its simulator order commit together. The existing arrival processor rechecks cash, shares and observation eligibility before filling at a later quote. A pending AI order expires after 120 seconds when eligible arrivals resume. Pausing or switching strategies cancels pending AI orders. Account metrics and order/fill history show the outcome using the same zero-fee, zero-slippage assumptions as Part 2. Replay and backtest do not enqueue AI reviews.

Pending reviews can be resumed after restart and are subject to the same freshness checks. A provider request interrupted by process shutdown can be repeated before the local result has committed. This is a single-process localhost design. A skipped review remains evidence even if later observations change the historical candle. Provider response text and IDs are retained locally for review. Preserve the SQLite database privately.

## Interaction

| Feature | Context | Result |
| --- | --- | --- |
| Chat | Question, recent matching conversation, displayed chart metadata and recent bars, recent stored observations, and summarized simulated accounts for this symbol | Read-only explanation, including what a recorded fill or skip means |
| Vision | PNG captured from Lightweight Charts, chart mode and timestamps, recent bars, and chart rules | LONG/SHORT/WAIT and a visual explanation tied to the captured chart |
| Live voice | Selected symbol, recent observation prices and source/receipt times, recent paper fills and balances at session start; microphone input flows to OpenAI over WebRTC | Real-time spoken explanation and the latest response transcript; End voice releases the browser microphone |

FastAPI sends the audio SDP offer with a read-only session configuration to OpenAI using the server-side key. The browser applies the SDP answer, sends microphone audio, and plays the remote track. Starting a new session refreshes the snapshot. No audio tools change account state. API denial, microphone denial, connection failure, timeout and symbol changes release any acquired microphone tracks. Live-provider access and a microphone-enabled localhost browser are required for a successful conversation.

OpenAI interfaces used in this part are documented in [Structured Outputs](https://developers.openai.com/api/docs/guides/structured-outputs?api-mode=responses) and [Realtime WebRTC](https://developers.openai.com/api/docs/guides/voice-webrtc?voice-api=realtime).
