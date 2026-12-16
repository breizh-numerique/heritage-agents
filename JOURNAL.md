# Lab journal

## Step 1 — raw call (2026-12-11)

**Setup:** Qwen2.5-14B-Instruct Q4_K_M, llama.cpp server-cuda on RTX 3060 12 GB,
16k context, KV cache q8_0, `--jinja`.

**Result:** 27 prompt + 243 completion tokens in 8.1 s → ~29 tokens/s.
Second run: 27 prompt + 233 completion tokens in 7.5 s

**What broke:** config read `OPENAI_*` while `.env` defines `LLM_*`; the test
passed because it set the wrong names itself. Kept `LLM_*`: provider-neutral, and
the OpenAI SDK silently reads `OPENAI_*` on its own.

**AI-500 (M1):** Chat Completions is stateless (full history sent each call);
Responses API keeps state server-side (`conversation`, `previous_response_id`).

## Step 2 — use a tool (2026-12-16)
**Tool:** a function used by the LLM to query our DB

**Improvement:** Better description of the DB and the tool to the model resulted in a better usage by the LLM, he got his result by using only one query to the DB, down from 5 calls when the description wasn't specific enough