#!/usr/bin/env python3
"""Deterministic tests for the Facebook caption shape (v3, 2026-11-03).

No API calls, no posting, no state writes. Run:

    python tests/test_caption_shape.py

v3 shape enforced by build_facebook_followup_message:

    block 1  -> HOOK: first visible line, no brand, no date, concrete fact
    block 2  -> take: point-of-view paragraph (two paragraphs in essay mode)
    block 3  -> "Also in the drop: ..." one-liner
    block 4  -> "Sagot sa comments: <question>?"
    block 5  -> "🌀 The Daily Drop · <Mon D> · Sources in the first comment."
    block 6  -> up to 5 hashtags, always last
"""
from __future__ import annotations

import os
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.chdir(ROOT)

import ai_news_discord as m  # noqa: E402  (path setup must run first)


LONG_TAKE = (
    "The price gap is the story here: a 115-inch screen now costs less than a used sedan, "
    "and the cheapest model is the one that actually sells, which flips the whole idea of a "
    "living room. For a Filipino builder this is the same pattern as compute: the top spec is "
    "the press release, the affordable tier is the product. Watch the financing offers next, "
    "because that is where the real adoption decision gets made. "
)  # > 320 chars so essay mode splits it


VOICE = {
    "facebook_caption": (
        "LG just put a 115-inch TV next to a P23,990 one, and the cheap one is the one that sells. "
        + LONG_TAKE
        + "Also in the drop: VSTECS on the memory crunch; Reddit logs you in; OpenAI rebuilt Git; Apple services hit $31.57B. "
        "Sagot sa comments: 115 inches or 24 inches, alin ang bibilhin mo? "
        "#VibeCodersPH #DailyDrop #AI #TechPH"
    ),
    "facebook_links_comment_intro": "Sources for today's drop:",
    "stories": [{"n": i + 1, "headline": f"Headline {i + 1}", "blurb": "Blurb."} for i in range(5)],
}

STORIES = [
    {
        "title": f"Raw story {i + 1}",
        "link": f"https://example.com/{i + 1}",
        "source": f"Source {i + 1}",
        "date": "2026-11-03 01:00:00+00:00",
        "desc": "Raw description.",
    }
    for i in range(5)
]


class CaptionShapeTest(unittest.TestCase):
    def build(self, voice, mode="punchy"):
        os.environ["VCPH_CAPTION_MODE"] = mode
        try:
            pack = m.build_facebook_followup_message(STORIES, voice)
        finally:
            os.environ.pop("VCPH_CAPTION_MODE", None)
        return pack.split("Caption:\n", 1)[1].split("\n\nFirst comment for links:", 1)[0]

    def test_first_line_is_the_hook_with_no_brand_or_date(self):
        cap = self.build(VOICE)
        first = cap.splitlines()[0]
        self.assertNotIn("🌀", first)
        self.assertNotIn("Daily Drop", first)
        self.assertNotIn("Sources", first)
        self.assertIn("115-inch", first)
        # The hook must be the first sentence, not a title.
        self.assertTrue(first[0].isupper(), first)

    def test_brand_and_date_signature_sits_at_the_end(self):
        cap = self.build(VOICE)
        self.assertRegex(cap, r"🌀 The Daily Drop · [A-Z][a-z]{2} \d{1,2} · Sources in the first comment\.")
        # signature comes after the question and before the hashtags
        self.assertLess(cap.index("Sagot sa comments:"), cap.index("🌀 The Daily Drop"))
        self.assertLess(cap.index("🌀 The Daily Drop"), cap.index("#VibeCodersPH"))

    def test_question_is_answerable_and_last_content_block(self):
        cap = self.build(VOICE)
        self.assertIn("Sagot sa comments:", cap)
        self.assertRegex(cap, r"Sagot sa comments: .+\?")

    def test_hashtags_are_capped_and_last(self):
        cap = self.build(VOICE)
        tags = re.findall(r"#[\w]+", cap)
        self.assertGreaterEqual(len(tags), 1)
        self.assertLessEqual(len(tags), 5)
        self.assertTrue(cap.rstrip().endswith(tags[-1]))

    def test_no_links_in_caption(self):
        self.assertNotIn("http", self.build(VOICE))

    def test_punchy_fits_budget_and_essay_is_longer(self):
        punchy = self.build(VOICE, mode="punchy")
        essay = self.build(VOICE, mode="essay")
        self.assertLessEqual(len(punchy), m._facebook_caption_budget("punchy"))
        self.assertLessEqual(len(essay), m._facebook_caption_budget("essay"))
        # essay mode splits a long take into two paragraphs, so it has one more block
        self.assertGreater(len(essay.split("\n\n")), len(punchy.split("\n\n")))

    def test_old_style_title_prefix_is_stripped(self):
        voice = dict(VOICE)
        voice["facebook_caption"] = "🌀 The Daily Drop, November 3, 2026\n\n" + VOICE["facebook_caption"]
        cap = self.build(voice)
        self.assertFalse(cap.startswith("🌀"))
        self.assertEqual(cap.count("🌀 The Daily Drop"), 1)

    def test_runaway_caption_keeps_hook_question_signature(self):
        voice = dict(VOICE)
        voice["facebook_caption"] = (
            "Hook line one is here. Also in the drop: " + ("filler story text. " * 80)
            + "Sagot sa comments: alin? #VibeCodersPH #DailyDrop"
        )
        cap = self.build(voice)
        self.assertLessEqual(len(cap), m._facebook_caption_budget("punchy"))
        self.assertTrue(cap.startswith("Hook line one is here."))
        self.assertIn("Sagot sa comments:", cap)
        self.assertIn("🌀 The Daily Drop", cap)

    def test_oversized_take_is_shortened_not_dropped(self):
        # A long take must survive as shortened text, not disappear from the post.
        voice = dict(VOICE)
        sentences = ["This sentence number %d carries the actual take value for the reader." % i for i in range(1, 16)]
        voice["facebook_caption"] = (
            "Hook line one is here. " + " ".join(sentences)
            + " Also in the drop: a; b; c. Sagot sa comments: alin? #VibeCodersPH #DailyDrop"
        )
        cap = self.build(voice)
        self.assertLessEqual(len(cap), m._facebook_caption_budget("punchy"))
        take_lines = [p for p in cap.split("\n\n") if "carries the actual take value" in p]
        self.assertTrue(take_lines, "take paragraph disappeared: " + cap)
        self.assertTrue(cap.startswith("Hook line one is here."))
        self.assertIn("Sagot sa comments:", cap)
        self.assertIn("🌀 The Daily Drop", cap)
        self.assertNotIn("Also in the drop", cap)  # least valuable block goes first

    def test_empty_caption_still_yields_full_shape(self):
        voice = dict(VOICE)
        voice["facebook_caption"] = ""
        cap = self.build(voice)
        self.assertGreater(len(cap), 100)
        self.assertIn("?", cap)
        self.assertIn("🌀 The Daily Drop", cap)
        self.assertIn("#VibeCodersPH", cap)

    def test_links_comment_keeps_all_five_sources(self):
        os.environ["VCPH_CAPTION_MODE"] = "punchy"
        try:
            pack = m.build_facebook_followup_message(STORIES, VOICE)
        finally:
            os.environ.pop("VCPH_CAPTION_MODE", None)
        for i in range(1, 6):
            self.assertIn(f"https://example.com/{i}", pack)


if __name__ == "__main__":
    unittest.main(verbosity=2)
