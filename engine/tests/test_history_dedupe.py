#!/usr/bin/env python3
"""Deterministic checks for cross-publisher history dedupe.

No API calls, no posting, no live database. Run:

    python tests/test_history_dedupe.py
"""
from __future__ import annotations

import os
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.chdir(ROOT)

import ai_news_discord as m  # noqa: E402


def posted(title: str, link: str, source: str) -> dict:
    return {
        "title": title,
        "title_norm": m._normalize_title(title),
        "url_norm": m._canonical_url(link),
        "source": source,
        "posted_at": "2026-12-16T01:00:00+00:00",
    }


class HistoryDedupeTest(unittest.TestCase):
    def test_reworded_samsung_home_credit_story_is_a_repeat(self):
        rows = [posted(
            "Samsung expands Galaxy financing in PH with Home Credit",
            "https://backendnews.net/samsung-expands-galaxy-financing-in-ph-with-home-credit/",
            "Back End News",
        )]
        reason = m._duplicate_reason({
            "title": "Samsung PH taps Home Credit to expand installment options",
            "link": "https://newsbytes.ph/2026/12/samsung-ph-home-credit-installments/",
            "source": "Newsbytes.ph",
        }, rows)
        self.assertIsNotNone(reason)
        self.assertIn("shared story terms", reason)

    def test_different_models_in_the_same_platform_are_not_repeats(self):
        rows = [posted(
            "GPT-6.3 Astra in GitHub Copilot",
            "https://github.blog/changelog/2026-12-13-gpt-6-3-astra/",
            "GitHub Changelog",
        )]
        reason = m._duplicate_reason({
            "title": "Kimi K3.1 Pro is now available in GitHub Copilot",
            "link": "https://github.blog/changelog/2026-12-15-kimi-k3-1-pro/",
            "source": "GitHub Changelog",
        }, rows)
        self.assertIsNone(reason)

    def test_amazon_direct_sale_and_hardware_roundup_are_not_repeats(self):
        rows = [posted(
            "Amazon plans to sell its Trainium AI chips directly to outside data centers",
            "https://example.com/amazon-trainium-direct",
            "The Decoder",
        )]
        reason = m._duplicate_reason({
            "title": "A deep dive into Amazon's Re:Invent 2026 hardware announcements, including Trainium4",
            "link": "https://example.com/amazon-reinvent-hardware",
            "source": "The Decoder",
        }, rows)
        self.assertIsNone(reason)

    def test_dict_meta_reworded_story_is_a_repeat(self):
        rows = [posted(
            "DICT, Meta sign online safety deal after months of talks",
            "https://example.com/dict-meta-sign",
            "Newsbytes.ph",
        )]
        reason = m._duplicate_reason({
            "title": "DICT, Meta agree on online safety and opportunity for Filipinos",
            "link": "https://example.com/dict-meta-agree",
            "source": "Rappler",
        }, rows)
        self.assertIsNotNone(reason)

    def test_two_different_google_stories_are_not_repeats(self):
        rows = [posted(
            "Google Takes on Meta's Muse With Gemini Agent",
            "https://example.com/google-muse-gemini",
            "The Decoder",
        )]
        reason = m._duplicate_reason({
            "title": "Google takes aim at Photoshop with its new Nano Banana 3 image model",
            "link": "https://example.com/google-nano-banana-3",
            "source": "The Decoder",
        }, rows)
        self.assertIsNone(reason)

    def test_two_different_codex_stories_are_not_repeats(self):
        rows = [posted(
            "How teams across MIXI build software with Codex",
            "https://example.com/mixi-codex",
            "OpenAI",
        )]
        reason = m._duplicate_reason({
            "title": "Perplexity builds and secures AI search with Codex and Daybreak",
            "link": "https://example.com/perplexity-codex",
            "source": "OpenAI",
        }, rows)
        self.assertIsNone(reason)

    def test_modelscope_and_minimax_stories_are_not_repeats(self):
        rows = [posted(
            "Dialogue with the open-source community ModelScope: More than just China's Hugging Face",
            "https://example.com/modelscope-dialogue",
            "Hugging Face Blog",
        )]
        reason = m._duplicate_reason({
            "title": "Minimax M4 ties Kimi K3.1 Pro as the top open Chinese AI model while cutting task costs by more than half",
            "link": "https://example.com/minimax-m4",
            "source": "The Decoder",
        }, rows)
        self.assertIsNone(reason)


if __name__ == "__main__":
    unittest.main(verbosity=2)
