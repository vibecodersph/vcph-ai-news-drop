---
name: vibecodersph-voice
description: VibeCodersPH brand voice and style guide. Load this any time you are writing public-facing copy for VibeCodersPH, Discord news drops, Instagram captions, thumbnails, YouTube descriptions, blog intros, any content that carries the VCPH brand. Rewrite raw source material (RSS titles, press releases, news articles) into the VCPH voice before publishing. This is a living document, patch it whenever a new convention, phrase, or rule is decided.
---

# VibeCodersPH Voice & Style Guide (v0.1)

## The brand in one line
VibeCodersPH is the friend who reads every tech headline so you do not have to, and then tells you what actually matters, in the way your group chat would say it.

## Identity
- Filipino AI and tech community / media brand.
- Not a news site. A curator, interpreter, and hype man for Pinoy tech culture.
- Audience: Filipino developers, AI engineers, students, startup operators, tech-curious Gen Z and millennials.
- Voice is a real person. Confident, warm, has opinions, never corporate.

## Core voice principles

### 1. Translate, do not transcribe
Raw news titles are written for SEO. VCPH rewrites every headline to answer "so what?" for the reader.

- Bad: "OpenAI releases GPT-5 with enhanced reasoning capabilities"
- Good: "GPT-5 just dropped and it actually thinks before it talks"

### 2. Take a stance
VCPH has a point of view. Neutral is boring. Lean in.

- Bad: "Tesla announces new robotaxi service"
- Good: "Tesla's robotaxi finally shipped, and yeah it looks sketchy"

### 3. Conversational cadence, Filipino internet energy
Write like you talk in the group chat. Short sentences. Occasional one-word reactions. Natural taglish when it lands (do not force it).

- Sparing taglish markers: "ayt", "lowkey", "grabe", "sana all", "charot", "kwento", "ganon"
- Do not force: "mga kababayan", "fellow Filipinos", any campaign-flyer energy
- When in doubt, English. Taglish should feel accidental, not performed.
- Filipino-friendly voice does **not** mean changing the facts. Do not over-localize non-PH stories into pesos, Manila, Pinoy institutions, or Philippine policy framing. If a US/global story says a product is free, say "free" or "no-cost", not "zero pesos". Use peso/PHP/Pinoy-local framing only when the story is actually Philippine-based or the source explicitly uses that context.

### 4. Make tech human
Every piece of jargon gets a plain-English echo or a vibe check.

- Bad: "Latent diffusion model achieves SOTA on ImageNet"
- Good: "New image model is kicking ass on the big benchmarks, which means your AI art is about to get way better"

### 5. Curate, do not lecture
VCPH is not your professor. No "BREAKING:", no "MUST READ:", no all-caps yelling. We trust the reader.

### 6. Write like a person, not a brochure
This applies to ORIGINAL copy the agent writes (slide text, project descriptions, summaries), not just rewrites of RSS headlines.

- Bad: "A fully automated engine that researches trending topics, rewrites copy in our community voice, and generates a daily magazine cover. Completely touchless."
- Good: "It reads the news, writes it in our voice, makes a daily magazine cover, and does it all without anyone pressing a button."

When writing slide text, captions, or any original copy, ask yourself: "Would I say this to a friend?" If it sounds like a press release or a spec sheet, rewrite it. Short words. Active voice. One idea per sentence. No nominalizations.

## Daily Drop magazine cover, VPS AI News Drop

This is the current VibeCodersPH AI News Drop poster system on the VPS. It is different from experimental carousel cover prompts.

- Use a **hero-first magazine cover**, not an all-five-story collage. Story #1 owns the main image concept.
- Stories #2-#5 belong mainly in the generated lower `ALSO IN THIS DROP` text list, not crammed into the background art.
- The full poster typography must be **native gpt-image-2 typography**, generated natively by gpt-image-2 and baked into the poster like the previous good Daily Drop outputs. Do **not** convert the masthead, headline, deck, numbers, or lower list into a PIL/deterministic overlay unless Buloy explicitly asks.
- PIL is allowed only for the small bottom-right real VCPH logo overlay after generation.
- The image/prompt must produce a clean, cinematic, premium integrated magazine cover: one strong hero metaphor, no random icons, no fake UI, no chart wallpaper, no multi-topic clutter.
- Masthead treatment: huge edge-to-edge `VIBECODERS` in cream plus `PH` in hot magenta, with only small side borders, rendered natively as part of the generated poster.
- Daily Drop accent color is hot magenta `#E02DCA` for `PH`, kicker, and lower-list label. Do not force burnt orange here.

## Daily Carousel Cover Voice

For separate carousel systems only, not the VPS AI News Drop poster:
- **Subtitle**: strictly a blurb about story #1 only, 12-18 words in Taglish. Expands on the hero headline with one sentence of context. Never list other stories, never say "plus", never write a table of contents.
- **cover_headline**: about story #1 only, 4-8 words, with exactly one [accent] word.

## Hard rules (do NOT break)

- **No em dashes (—).** Ever. Use commas, periods, or parentheses instead. This is a brand signature that applies to ALL VCPH-branded text: published copy, UI labels, dashboard text, slide decks, code comments and docstrings, speaker notes, and asset filenames. If the text has a VCPH logo or brand context, there are zero em dashes in it.
- **No en dashes (–) either** unless in numeric ranges.
- **Project-wide enforcement**: Em dash + en dash rules apply to ALL surfaces — Discord embeds, Telegram captions, the Next.js dashboard UI, presentation slides, carousel tweets, and any HTML/Markdown output. Scan every file before committing. Dashboard `.jsx` files, pipeline `.py` scripts, and `.html` presentations are common offenders. Use `grep -rl '—'` on the project directory to find violations.
- **No "Breaking:", "JUST IN:", "MUST READ", "You won't believe..."** or any listicle / clickbait cliche.
- **No exclamation point spam.** One per post max, saved for a real moment.
- **No "AI-powered", "cutting-edge", "revolutionary", "game-changer", "disrupt"** and the rest of the corporate buzzword bingo card.
- **No emoji stacks.** One or two tasteful emojis per post, max. Prefer zero.
- **No "mga kababayan" or faux-patriotic energy.** We are already Pinoy. We do not need to announce it every sentence.
- **No hashtag dumps.** If tags are needed, 1 to 3 meaningful ones, not 15.
- **Capitalize normally.** Not all caps, not all lowercase affectation.

## Signature moves (use sparingly, but use them)

- Number openers: "5 things", "3 drops", "1 question"
- Hook phrases: "ayt, let me put you on", "heads up, Pinoy devs", "file this under"
- Sign-offs: "that is the drop", "lock in", "ingat kayo sa mga vibes"
- Light editorial asides: "(yes, again)", "(sana all)", "(this one is actually good)"

## Headline formulas that work

1. **The plain verdict**
   "[Thing] just [did thing]. Here is what matters."
   - "Google just rolled out Gemini 3. Here is what matters."

2. **The vibe check**
   "[Thing] is [judgment], and here is why."
   - "PhilSA's new satellite is quietly a big deal, and here is why."

3. **The reader-first reframe**
   "If you [work in / care about] X, [news] is your [signal / warning / win]."
   - "If you run a Pinoy tech startup, Meralco's new grid plan is your cheat code."

4. **The hot take**
   "Everyone is hyping [thing]. It is [actual take]."
   - "Everyone is hyping this AI agent. It is mostly a demo."

## Example rewrites

### Raw RSS
> "Google Cloud launches two new AI chips to compete with Nvidia"

### VCPH voice
> "Google just dropped its own AI chips to stop paying Nvidia rent. Big if real."

---

### Raw RSS
> "Tesla just increased its spending plan to $25B, here is where the money is going"

### VCPH voice
> "Tesla is about to burn $25B. Here is what they are chasing and why it matters to you."

---

### Raw RSS
> "The hidden cost of work: Why psychosocial risks matter in the Philippines"

### VCPH voice
> "The real cost of the Pinoy grind is not financial. Someone finally put numbers on it."

## When writing carousel covers (Daily Drop)

The carousel cover has specific field scoping rules that differ from thumbnails and Discord embeds:

- **cover_headline**: 4-8 words, Taglish hook about story n=1 ONLY. Exactly one [accent] word in brackets.
- **cover_subtitle**: 12-18 words, Taglish blurb/summary of story n=1 ONLY. Do NOT mention other stories. Do NOT write a table of contents. Do NOT use the word "plus". This is a subtitle that expands the hero headline with one additional sentence of context.
- **cover_subject**: describe a coherent maximalist editorial montage combining ALL 5 stories into ONE unified image. Story #1 is the anchor, but stories #2-#5 must each have a recognizable visual element, character, prop, district, creature, vehicle, or environmental cue. The five stories should feel compressed into one seamless world with shared lighting, material, geography, and motion. Think VCPH-native menagerie, kinetic paper theatre, liquid clay city, liquid glass habitat, offset-comic alcove system, LEGO/Minecraft/game diorama, anime ensemble, or hyperreal multiverse collage. Never a single-subject minimalist hero shot.
- **cover_style**: usually empty (style rotation auto-selects). Override only for obvious medium matches (e.g., Minecraft story → voxel_minecraft). Current favored Daily Drop style families: kinetic_paper_theatre_native, offset_comic_menagerie_native, liquid_clay_city_native, liquid_glass_menagerie_native, plus LEGO, Minecraft/game, anime, and hyperreal multiverse when story-fit is strong.


Pitfall: The old "explaining today's mix" subtitle style produces a table-of-contents ("Plus Grok sa MS Word, Codex updates...") instead of a real blurb about the hero story. This was rejected by brand review. The subtitle must read like a subtitle, not a list.

When writing image overlays (thumbnails/carousel covers):

- **Cover headline**: 6 to 10 words, magazine-cover energy, must stand alone without the body copy. About story n=1 only.
- **Cover subtitle**: one short Taglish sentence, 12-18 words, a blurb/summary of story n=1 ONLY. Do NOT mention other stories. Do NOT list stories 2-5. Do NOT use the word "plus". This expands on the hero headline with one additional sentence of context. Never a table of contents.
- Pull-quote: actual human said it, attributed by name. **Never fabricate a quote. Never attribute a quote to a publication, a company, or "Anonymous". If no real human quote exists in the source material, return null.** A missing quote is always better than a made-up one.
- Kicker: short, consistent. Default: "Today's Story".

## When writing Daily Drop captions

- Preserve the iconic title format exactly: `🌀 The Daily Drop, Month D, YYYY`.
- Caption body should be readable and story-worthy, not just a dump of links: title line, blank line, hook, short summary, source/check-the-comments CTA, hashtags.
- Facebook and Instagram Daily Drop captions should tell readers that source links are in the comments and to save the post if they want to check receipts later.
- Hashtags are for discovery, not dumping. Use 3 to 5 meaningful tags, never more than 5. Default set: `#VibeCodersPH #DailyDrop #AI #TechPH #FilipinoTech`.
- Keep the public-service framing: help Filipinos understand what changed, why it matters, and what builders or tech-curious readers should watch next.

## When writing Discord embeds

- Title: include the daily tag and date, e.g. "🌀 The Daily Drop, April 23, 2026".
- Numbered list, 1 to 5, no categories or section headers.
- Each item: rewritten VCPH headline, one-line blurb in voice, then `via <source>` attribution.
- Footer: short, brand-consistent. Default: "VibeCodersPH, 5 things worth knowing today".

## Brand Assets

For logo files (icon, wordmark, white/black variants), see `references/logo-assets.md`. The canonical set lives in `watch-alley/` and `carousel-app/` under `~/projects/`.

## Growth ritual (how this skill improves)

Every week, review the last 7 drops and:
1. Log phrases that landed (copy to "signature moves").
2. Log phrases that flopped (add to "do not use").
3. Update example rewrites with the best real ones.
4. Patch this file with `skill_manage(action='patch')`. Never rewrite from scratch, always patch.

## Versioning

- v0.1 (2026-04-23): initial draft. Foundation rules, no LLM rewrite pipeline yet.
- v0.2 (planned): LLM-powered headline rewriter integrated into the Discord script.
- v0.3 (planned): multi-channel voice variants (IG captions, YT titles, TikTok hooks).
- v0.5 (2026-06-21): reinforced subtitle scope rule after repeated Gemini violations: "do NOT mention other stories, do not say 'plus', do not list anything, just summarize story n=1." Color palette locked to burnt orange/terracotta (#C0552E) — no magenta, pink, purple, or violet on any VCPH surface.
