# VibeCodersPH Daily Drop Native Text Recovery Milestone

Date: 2026-07-28 UTC / 2026-07-29 PHT

Approved milestone cover:

- VPS: `/home/hermes/.hermes/state/native_text_recovery_previews/native_anime_keyframe.jpg`
- Local: `/Users/buloy/Downloads/vcph_native_recovery/native_anime_keyframe.jpg`

Decision:

- The Daily Drop poster text must be generated natively by gpt-image-2 as part of the poster.
- Do not replace the masthead, issue line, headline, deck, lower list, or numbers with PIL/deterministic overlays unless Buloy explicitly asks.
- PIL is allowed only for the real bottom-right VCPH logo overlay after generation.
- The correct architecture prints: `masthead/text rendered natively by gpt-image-2`.
- The broken architecture printed: `Deterministic Daily Drop text overlay applied`; avoid that path.

Visual standard:

- 4:5 portrait, 1536x1920.
- Huge near edge-to-edge `VIBECODERS` in cream and `PH` in hot magenta `#E02DCA`.
- `TODAY'S STORY`, hero line, deck, `ALSO IN THIS DROP`, numbers 02-05, and lower story titles are all baked into the generated poster.
- Hero-first art direction. Story #1 owns the image concept.
- Stories #2-#5 belong mainly in the lower generated text list.
- No all-five-story collage, no icon soup, no fake UI, no chart wallpaper, no low-poly.

Git recovery points:

- `bb35515` captured the broken PIL-overlay state before restore.
- `c27ecf2` restored native gpt-image text layout.
- Tag `native-text-restored-20260728` points to the restored native-text script.

Rollback command:

```bash
cd /home/hermes/.hermes/scripts
git checkout native-text-restored-20260728 -- ai_news_discord.py
```

Production reminder:

- Cron job `c9852847334c` runs the VPS script at 0 1 * * * UTC, 9 AM PHT.
- Cron `deliver` should stay local because the script posts to Telegram/Discord/Facebook directly.
- Do not expose tokens or webhook URLs in logs or chat.
