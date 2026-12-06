---
tags:
  - dsh
  - llm
  - troubleshooting
created: 2026-12-06
---
# DSH context-window crash: the max_tokens budget nobody subtracts

A hard provider cap 400 during a long PCB-agent session looked mysterious — the harness believed it had 128K of room. Root cause is arithmetic:

```
prompt_tokens + max_tokens ≤ provider hard cap (131072)
```

- The harness model row advertised `contextWindow: 128000`, but the llm plugin defaults `DEFAULT_MAX_TOKENS = 32768` (`dsh-llm-pi-ai/lib/index.js:961`) — **nothing subtracts max_tokens from the advertised window**.
- So any prompt ≥ 98 304 tokens = instant 400: `CONTEXT_WINDOW_EXCEEDED: prompt (98518) + max tokens (32768) exceeds the context (131072)`. The harness never saw trouble because it budgeted against 128K.

## Fix: user overlay in cordis.patch.yml

`~/.dsh/profiles/web/cordis.patch.yml` is merged over the built-in `cordis.yml` and survives DSH upgrades (hot-reload, no restart). Model row set to `contextWindow: 112000`, `maxTokens: 16384` → worst case 112 000 + 16 384 = 128 384 ≤ 131 072 (margin 2 688). 16K output was ample (largest reply in that session: 5 124 tok).

Gateway belt-and-braces (server side, `strata-qwen3.8-flash-next-iq3_s.json`): `"fit_max_tokens": true` makes the gateway shrink `max_tokens` to fit instead of rejecting.

After the fix, an agent that ignores folding nudges hits the 112K ceiling and gets the graceful harness overflow path instead of a provider 400.

## Gotchas

- **Never press "continue" right after a 400 context-window error** — DSH re-sends the oversized prompt cold; the gateway stalls on a ~98K cold request (`pi-ai stream idle timeout after 300000ms`, twice, session dies). Fix the config first.
- billion-context folding is **model-driven, not automatic**: at ~50K compressible tokens the model receives a fold nudge and must call `compress`; if it never calls, nothing folds (a 106-msg / 50.6K-tok fold was offered and lost).
- A malformed `compress` call drops the whole entry: passing `{"id":"m00001–m00002", topic, summary}` instead of `{startId, endId, summary}` → `Compression FAILED: no valid ranges parsed (kind=no-valid-ranges, dropped=4)`. In code-mode (PTC) sessions only `run_code` is exposed, so `compress` arrives as `compress: unknown` with no schema — the standard agent preset has full first-class tool schemas.

Forensics on the logs themselves: [[AI/Dsh_Session_Log_Forensics]]. Config map: [[Systems_and_Security/Linux/EndeavourOS_System_Architecture]].

> Source: DSH conversation "PCB Context Crash Diagnostic" (2026-10-21)
