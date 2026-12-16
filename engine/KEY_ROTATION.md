# Key rotation ledger (Daily Drop)

Since 2026-12-16 the Daily Drop reads its secrets from
`C:\Users\viron\projects\vcph-ai-news-drop\var\.env`. The older
`C:\Users\viron\.hermes\.env` still serves other tools and projects, so a rotated
key must be updated in both files until those tools move to the project env.

| Key | Status | Notes |
|---|---|---|
| OPENAI_API_KEY | active | gpt-image-2.6 cover gen, plus OpenAI fallbacks |
| GEMINI_API_KEY | active | Nano Banana 3 fallback painter and optional Lyria 4 audio |
| META_SYSTEM_USER_ACCESS_TOKEN_VIBECODERSPH | active | FB page posting |
| VCPH_DEEPSEEK_API_KEY / DEEPSEEK_API_KEY | active | voice rewrite and visual QA via `deepseek-flash` |
| TELEGRAM_BOT_TOKEN | active | delivery and watchdog alerts |
| VCPH_DISCORD_WEBHOOK_URL | active | Discord delivery |

- Image pin: `gpt-image-2.6-sunburst`. Fallback pin: `VCPH_GEMINI_IMAGE_MODEL=gemini-nano-banana-3`.
- Voice and QA pin: `deepseek-flash` (DeepSeek V4.1 Flash 1017). `deepseek-v4-pro` silently ignores image input.
- If a run logs `insufficient_quota` or `no api key`, check both env files and this ledger first.
- Never print or commit a key. `var/` and `.env` are gitignored.
