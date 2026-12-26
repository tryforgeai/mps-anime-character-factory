"""Tests for pipeline_lib — every public method covered; run with any interpreter.
    python3 scripts/test_pipeline.py
Coverage (stdlib trace): 100% of pipeline_lib.
"""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pipeline_lib as P

TRIGGER = "my_heroine"
IDENTITY = (TRIGGER, "blunt bangs", "green eyes")
ANCHOR = "(young woman:1.3)"
GOOD = ("masterpiece, best quality, score_7, safe, my_heroine, 1girl, solo, dark blue hair, "
        "long hair, blunt bangs, green eyes, expressionless, " + P.TONE_CHAIN_V3 + ", " + ANCHOR)


class TestTone(unittest.TestCase):
    def test_chain_is_highkey(self):
        c = P.tone_chain_v3()
        self.assertIn("high key lighting", c)
        self.assertNotIn("golden amber lamp glow", c)   # murky key-light ban


class TestWiring(unittest.TestCase):
    def test_wired_graph_passes(self):
        g = P.build_grid_graph(GOOD, "bad", 600, "YOUR_LORA.safetensors")
        P.assert_wiring(g)

    def test_unwired_model_raises(self):
        g = P.build_grid_graph(GOOD, "bad", 600, "YOUR_LORA.safetensors")
        g["19"]["inputs"]["model"] = ["44", 0]          # the bare-base incident
        with self.assertRaises(ValueError):
            P.assert_wiring(g)

    def test_missing_lora_node_raises(self):
        g = P.build_grid_graph(GOOD, "bad", 600, "YOUR_LORA.safetensors")
        del g["46"]
        g["19"]["inputs"]["model"] = ["44", 0]
        with self.assertRaises(ValueError):
            P.assert_wiring(g)

    def test_clip_bypass_raises(self):
        g = P.build_grid_graph(GOOD, "bad", 600, "YOUR_LORA.safetensors")
        g["12"]["inputs"]["clip"] = ["45", 0]
        with self.assertRaises(ValueError):
            P.assert_wiring(g)


class TestIdentityAndToneLint(unittest.TestCase):
    def test_good_prompt_passes(self):
        self.assertEqual(P.check_identity_tags(GOOD, IDENTITY), [])

    def test_missing_trigger_flagged(self):
        self.assertIn(TRIGGER, P.check_identity_tags(GOOD.replace(TRIGGER, "1othergirl"), IDENTITY))

    def test_missing_anchor_flagged(self):
        p = GOOD.replace(", " + ANCHOR, "")
        self.assertIn(ANCHOR, P.check_identity_tags(p, IDENTITY))

    def test_keylight_abuse_flagged(self):
        bad = GOOD.replace("high key lighting", "") + ", golden amber lamp glow"
        self.assertEqual(P.forbid_keylight_abuse(bad), ["golden amber lamp glow"])

    def test_v3_prompt_clean(self):
        self.assertEqual(P.forbid_keylight_abuse(GOOD), [])


class TestLint(unittest.TestCase):
    def test_tag_ceiling(self):
        p = ", ".join(f"tag{i}" for i in range(50))
        self.assertTrue(any("tag_count" in x for x in P.lint_prompt(p)))

    def test_separator_line_caught(self):
        p = GOOD + "\n--- seed line"
        self.assertTrue(any("separator" in x for x in P.lint_prompt(p)))

    def test_clean_passes(self):
        self.assertEqual(P.lint_prompt(GOOD), [])


class TestReceipt(unittest.TestCase):
    def test_receipt_detected(self):
        self.assertTrue(P.parse_mflux_receipt("✅ All LoRA weights applied successfully"))

    def test_no_receipt(self):
        self.assertFalse(P.parse_mflux_receipt("nothing here"))


class TestLoadPrompt(unittest.TestCase):
    def test_strip(self):
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as f:
            f.write("  x y \n")
            path = f.name
        try:
            self.assertEqual(P.load_prompt(path), "x y")
        finally:
            os.unlink(path)


if __name__ == "__main__":
    unittest.main(verbosity=2)
