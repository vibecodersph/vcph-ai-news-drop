# AGENTS.md

Operating brief for any agent working in `C:\Users\viron\projects\vcph-ai-news-drop`.

Read this, then `README.md`, then `docs/2026-11-26-gif-and-model-research.md` before making anything. Load the `deadpan-poster` skill for still cards and `viron-creative-direction` when a choice is about taste. `C:\Users\viron\projects\vcph-drop-v2\AGENTS.md` holds the house rules in their original wording.

## Mission

Keep the Vibe Coders PH AI News Drop worth stopping for. One absurd but literally true premise, told the way a Filipino builder would tell it, with an opinion and not a press release.

## Hard rules (a failure, not a preference)

1. **No em dashes and no en dashes** anywhere in published copy.
2. **No colons in prose.** Headlines and captions read like a person typing on a phone.
3. **English tech nouns stay English.** `cloud`, `server`, `model`, `repo`, `prompt`, `token`. Never `ulap`, `talaksan`, `sapot-lugulan`.
4. **Never announce the opinion.** No `Ito ang take namin`, `Ang take ko`, `Para sa amin`. State the view as a plain sentence and let the evidence carry it.
5. **Never invent a first-person memory** or a quote from a private person. Reactions are evidence of a mood, paraphrased.
6. **AI and builder news only.** No consumer gadget launches, no matter how funny the toilet is.
7. **Two independent sources** for every fact on the card and in the caption. Check the Page's last 7 days so a story is not repeated.
8. **The premise is the news.** If the poster needs the caption to explain it, the poster is wrong.
9. **No real person, no brand logo, no app icon** in generated art. Every figure is invented and fictional.
10. **Nothing posts without Viron's yes** on the exact caption and first comment.

## Voice

A normal citizen who is also a columnist. Hook, story, punchline. The opinion is in front and the numbers are in the sources comment, one or two in the whole piece at most. Reads as Filipino, not as translated English: build the line on a construction people already know and say it out loud before it goes on a card.

## Lane A. Daily still poster

The proven path, still the default.

1. Pick the story. Two sources, not already on the Page in the last 7 days, AI or builder news.
2. Write the premise in one sentence. If it is a thing a reader can hold, use *tiny head*. If it is a number or verdict, use *object head*. If it is scale or a crowd, use *colossal object*.
3. Write the prompt with the exact word whitelist, the palette (max four colours), the clean futuristic set, and an empty darker bottom-right corner.
4. Generate: `gpt-image-2.6-sunburst`, `1536x1920`, `quality high`, `output_format jpeg`.
5. Overlay the wordmark, no plate and no full-width gradient. Only a faint glow behind the mark.
6. Read every word against the whitelist. Check the 320px thumbnail. Then caption and first comment.

## Lane B. SPRITE STRIP (the GIF)

Native GPT Image 2.6, reference-conditioned, no animation code. Read [`docs/format-sprite-strip.md`](docs/format-sprite-strip.md).

1. The cast is in `editions/2026-11-26-coder-run/cast.png`: tarsier, coder girl, masked fighter, CRT robot. The coder girl is the protagonist.
2. Crop the character. Do not describe the character from text alone; the strip will lose the face and clothes.
3. Call `POST /v1/images/edits` with the cropped character as `image`, `model=gpt-image-2.6-sunburst`, `size=768x960`, `quality=high`, `output_format=gif`, `frame_count=6`, and the strip prompt from `editions/2026-11-26-coder-run/prompt.md`. Change only the action, not the stage.
4. **Check the loop.** Frame six against frame one must sit in the same difference range as the other transitions. If it spikes, trim to the true cycle.
5. **Fix drifted colour only.** If a stripe comes back in the wrong hue, remap that one hue. Do not touch the art.
6. Stamp the wordmark only: `scripts/gif_loop.py --logo ... --logo-mode light --logo-width 0.26 --no-colour-match --no-close --mp4 ... --repeat 4`.
7. Gate it: character readable at 320 px, full body, no cropped limbs, clean loop, no text in the art.
8. The GIF goes to Facebook, X, Discord and Telegram. The MP4 goes to Instagram.

Nine frames at 768x960 is accepted by the API but comes back cropped and washed. Do not use it.

## Lane C. Inbound take

Viron drops a YouTube link, an article, a post, a screenshot. He wants the Page's version of it, in our voice, with our opinion.

1. Save the link and his exact words in `inbound/YYYY-MM-DD-slug.md` from the template.
2. Get the material. For YouTube, load the `watch` skill for the transcript and frames. For an article, fetch the page and the primary source it cites.
3. Build a fact table. Claim, source, link, confidence. Anything single-sourced is marked and does not go on the card.
4. Find the angle, not the summary. What does this change for a Filipino builder, student, VA, or small team? What is the contrarian read that is still true?
5. Choose the format. Still poster by default. GIF only if the premise is physical. Carousel or Reel only if the story has steps.
6. Make it, gate it, then bring Viron the card plus three caption options and the first comment.

## Gates before anything is called ready

| Gate | How |
|---|---|
| Words | Read every word on the card against the whitelist. A misspelled card is never shown as ready. |
| Thumbnail | 320px wide, premise readable in one second, headline not clipped. |
| Caption | No em dash, no colon in prose, no banned phrases, hook in the first line, question at the end. |
| File size | GIF under 8 MB. Poster preview under 1 MB when committed. |
| Repeat | The story is not on the Page in the last 7 days. |
| Sources | Two independent links, in the first comment. |

## Files

```
editions/YYYY-MM-DD-slug/
  prompt.md        the exact prompt and model settings
  poster.gif       the published asset
  poster.mp4       the Instagram twin
  caption.md       caption and first comment, as posted
  sources.md       the two or more links
```

`inbound/` uses `_template.md`. Never delete an edition after it posts. The record is the asset.

## Models and commands

| Job | Model |
|---|---|
| Voice, angle, caption | `deepseek-flash` (V4.1 Flash, 2026-10-17), reasoning `max` |
| Vision QA on the card | `deepseek-flash` (the only DeepSeek model that sees images) |
| Still poster | `gpt-image-2.6-sunburst`, 1536x1920, high |
| GIF | `gpt-image-2.6-sunburst`, 768x960, 6 frames |
| Fast draft image | `gpt-image-2.6-flare` |

Pillow lives in `C:\Users\viron\projects\carousel-app\.venv\Scripts\python.exe`. A bare `python` has no PIL. Pass native Windows paths to scripts, never `~/...`.

## Do not touch

- The live Windows task `VCPH Daily Drop` and the script it runs during its 09:00 window.
- `~/.hermes/.env`. Read it, never print it, never commit it.
- `vcph-drop-v2` while its queue task is armed, unless the task itself is the subject.

## Known traps

- GPT Image 2.6 GIF is a sprite sheet, not video. Six frames is the practical ceiling at poster-ish sizes, and the sheet must stay under 3840 px on its longest edge. Two- and four-frame requests do not buy a bigger frame; the packer still reserves four columns.
- Six panels rarely contain six unique poses. Compare them pairwise and cut to the real cycle before shipping.
- Nine frames at 768x960 passes the API and fails the eye: cropped character, washed stripes.
- The model drifts the global tint between frames. Check the loop before calling it done.
- Frame six never exactly equals frame one. Either trim to the cycle or let `gif_loop.py` append frame one.
- Instagram will not take a GIF in the feed. Post the MP4.
- Facebook treats a GIF post as a photo, not a video, in some surfaces. Watch the reach before betting a slot on it.
