#!/usr/bin/env python3
"""Unit tests with fake whisper JSON. No network, no model. Run: python3 test_vidscribe.py"""
import math, os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
import vidscribe as v


def fake(text, p, dur=3.0):
    toks = [{"text": w, "p": p, "offsets": {"from": i * 300, "to": i * 300 + 250}} for i, w in enumerate(text.split())]
    toks.append({"text": "[_TT_150]", "p": 0.9, "offsets": {"from": 0, "to": 0}})
    return {"transcription": [{"offsets": {"from": 0, "to": int(dur * 1000)}, "text": " " + text, "tokens": toks}]}


class T(unittest.TestCase):
    def test_he_wins(self):
        en, he = v.parse_whisper(fake("shalom hello", 0.3)), v.parse_whisper(fake("שלום עולם", 0.9))
        self.assertEqual(v.pick(en, he)[0], "he")

    def test_en_wins(self):
        en, he = v.parse_whisper(fake("hello world", 0.9)), v.parse_whisper(fake("hello wurld", 0.5))
        self.assertEqual(v.pick(en, he)[0], "en")

    def test_loop_goes_en(self):
        en, he = v.parse_whisper(fake("a b c", 0.2)), v.parse_whisper(fake("כן " * 10, 0.99))
        self.assertEqual(v.pick(en, he)[0], "en")

    def test_real_case_he_slightly_better(self):
        # real run: he -0.05 vs en -0.11 must give HE
        self.assertEqual(v.pick({"segments": [{"start": 0, "end": 3, "avg_logprob": -0.11}], "text": "x"},
                                {"segments": [{"start": 0, "end": 3, "avg_logprob": -0.05}], "text": "שלום"})[0], "he")

    def test_cli_default_margin_is_pick_scale(self):
        # defect 2 (12-03 real run): main passed the old 0.3 call-code margin; the CLI default must equal the pick scale
        import argparse
        self.assertEqual(v.MARGIN, v.SAME_MARGIN)
        self.assertLess(v.MARGIN, 0.1)
        src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts", "vidscribe.py"), encoding="utf-8").read()
        self.assertIn("default=MARGIN", src)

    def test_en_better_by_more_than_default_margin_wins_en(self):
        en = {"segments": [{"start": 0, "end": 3, "avg_logprob": -0.05}], "text": "hello"}
        he = {"segments": [{"start": 0, "end": 3, "avg_logprob": -0.30}], "text": "hello"}
        self.assertEqual(v.pick(en, he, v.MARGIN)[0], "en")

    def test_hebrew_letters_never_lost(self):
        en = {"segments": [{"start": 0, "end": 3, "avg_logprob": -0.1}], "text": "hello"}
        he = {"segments": [{"start": 0, "end": 3, "avg_logprob": -0.5}], "text": "שלום"}
        self.assertEqual(v.pick(en, he)[0], "he")

    def test_real_silencedetect(self):
        lines = "silence_start: 3.2765\nsilence_end: 4.832125 | silence_duration: 1.555625"
        sil = [(float(lines.split("silence_start: ")[1].split()[0]), 4.832125)]
        p = v.make_pieces(sil, 8.1)
        self.assertEqual(len(p), 2)
        self.assertAlmostEqual(p[0][1], 4.054, places=2)

    def test_window_only_own_words(self):
        toks = [{"text": " שלום", "t0": 0.0, "t1": 1.0, "p": 1}, {"text": " עולם", "t0": 4.0, "t1": 5.0, "p": 1}]
        pc = {"start": 0, "end": 5, "chosen": "he", "text": {"he": "שלום עולם", "en": ""}, "tokens": {"he": toks, "en": []}}
        self.assertEqual(v.window_text(pc, "he", 0, 2), "שלום")
        self.assertEqual(v.window_text(pc, "he", 4, 6), "עולם")

    def test_word_never_split(self):
        # real case: "ביום" came as tokens " בי" (1.9 s) + "ום" (2.1 s); the 2 s window edge must not split it
        toks = [{"text": " פגישה", "t0": 1.0, "t1": 1.8, "p": 1}, {"text": " בי", "t0": 1.9, "t1": 2.0, "p": 1},
                {"text": "ום", "t0": 2.0, "t1": 2.3, "p": 1}, {"text": " שלישי", "t0": 2.4, "t1": 3.0, "p": 1}, {"text": ".", "t0": 3.0, "t1": 3.1, "p": 1}]
        pc = {"start": 0, "end": 4, "chosen": "he", "text": {"he": "פגישה ביום שלישי.", "en": ""}, "tokens": {"he": toks, "en": []}}
        self.assertEqual(v.window_text(pc, "he", 0, 2), "פגישה ביום")
        self.assertEqual(v.window_text(pc, "he", 2, 4), "שלישי.")

    def test_special_tokens_skipped(self):
        d = v.parse_whisper(fake("a b", 0.5))
        self.assertEqual(len(d["tokens"]), 2)
        self.assertAlmostEqual(v.avg_lp(d), math.log(0.5), places=3)

    def test_stutter(self):
        t = "אני אני אני רוצה"
        self.assertEqual(v.clean(t, True), t)
        self.assertEqual(v.clean(t, False), "אני רוצה")

    def test_hallucination(self):
        self.assertEqual(v.clean("Thanks for watching"), "")

    def test_pieces_merge(self):
        p = v.make_pieces([(1.0, 1.4), (3.0, 3.4), (10.0, 10.4)], 12.0)
        self.assertEqual(p[0][0], 0.0)
        self.assertEqual(p[-1][1], 12.0)
        self.assertTrue(all(b - a >= 2 for a, b in p))
        self.assertEqual([a for a, _ in p[1:]], [b for _, b in p[:-1]])

    def test_pieces_hard_cut(self):
        p = v.make_pieces([], 70.0)
        self.assertTrue(all(b - a <= 30.0 for a, b in p))

    def test_bundle_shape(self):
        pc = [{"start": 0, "end": 4, "chosen": "he", "text": {"he": "שלום", "en": "shalom"}}]
        md = v.build_bundle(pc, ["frames/f_0001.jpg", "frames/f_0002.jpg"], 5, 8)
        self.assertIn("## [00:00-00:05] frame: frames/f_0001.jpg", md)
        self.assertIn("[HE] שלום", md)
        self.assertIn("other [EN]: shalom", md)
        self.assertIn("(no speech)", md)

    def test_frames_past_audio_end_have_sane_window(self):
        md = v.build_bundle([], ["f1", "f2", "f3"], 5, 6)
        self.assertNotIn("[00:10-00:06]", md)
        self.assertIn("## [00:10-00:15] frame: f3", md)

    def test_tone_from_result(self):
        res = [{"labels": ["生气/angry", "开心/happy", "中立/neutral"], "scores": [0.1, 0.2, 0.7]}]
        t = v.tone_from_result(res)
        self.assertEqual(t["label"], "neutral")
        self.assertEqual([x["label"] for x in t["top3"]], ["neutral", "happy", "angry"])

    def test_tone_in_bundle_per_window(self):
        tone = {"label": "happy", "score": 0.81, "top3": []}
        pc = [{"start": 0, "end": 4, "chosen": "en", "text": {"he": "", "en": "hello"}, "tone": tone},
              {"start": 6, "end": 9, "chosen": "en", "text": {"he": "", "en": "bye"}}]
        md = v.build_bundle(pc, ["f1", "f2"], 5, 10)
        first, second = md.split("## [00:05")
        self.assertIn("tone: happy (0.81)", first)
        self.assertNotIn("tone:", second)

    def test_no_tone_without_flag(self):
        pc = [{"start": 0, "end": 4, "chosen": "en", "text": {"he": "", "en": "hello"}}]
        self.assertNotIn("tone:", v.build_bundle(pc, ["f1"], 5, 5))


if __name__ == "__main__":
    unittest.main()
