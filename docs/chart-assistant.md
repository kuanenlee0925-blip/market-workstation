# Chart assistant

The read-only assistant uses OpenAI Agents SDK 0.24.0 with OpenAI Python 3.52.0. It appears below the chart and follows the existing terminal palette and responsive layout. It cannot place orders.

Copy `.env.example` to `.env` and set OPENAI_API_KEY privately on this computer. Restart FastAPI after configuration changes. `OPENAI_CHAT_MODEL` and `OPENAI_VISION_MODEL` default to gpt-5-mini. New chat replies and chart assessments need an API connection and provider access.

Each Send creates a browser PNG and copies the displayed bars, symbol, interval, market mode, chart timestamp, source timestamp and receipt timestamp. The backend assigns a snapshot ID. Captures exclude previous indicator/decision markers. The current question and choice definitions are loaded from `backend/decision_rules.json` and frozen for that message. These are educational direction labels and do not represent executable short positions.

`read_decision_rules` returns the definitions. `assess_chart` sends the frozen PNG, timestamps, provenance, recent bars and rules to the multimodal Responses API. It returns a LONG, SHORT or WAIT choice and an explanation. Missing credentials, insufficient completed candles, timeouts, malformed answers and refusals appear as errors. The SDK selects tools, and its tracing is disabled. The chat model also sees a point-in-time summary of recent stored quotes, balances, fills and latest AI decisions for up to three accounts/runs of that symbol.

SQLite `chat_turns` preserves requests, captured images, frozen rules, responses and tool results. Existing turns are not overwritten. Context includes up to 12 previous turns of the same symbol and mode in the conversation. New chat starts a fresh conversation; it retains old evidence in SQLite. The history is currently maintained through the backend conversation ID in the open page; reloading starts a new visible chat. A full chat-history browser is not implemented.

The chart result and marker update from the tool result only if the symbol, mode, interval, range and displayed bars still match. Older results remain readable in their chat turn. Vision is read-only and has no connection to the simulated order engine.

Verification: automated SDK tools, controlled provider contract/error checks and labeled browser response fixtures are offline checks. No real provider request has run because no backend API key was configured. Complete the three course questions against two different snapshots once credentials and model access are available. Check both returned chart times, tool names, probability and marker; save actual evidence without substituting fixture results.

Sources checked: https://developers.openai.com/api/docs/guides/agents/quickstart and https://developers.openai.com/api/docs/guides/decisions .
