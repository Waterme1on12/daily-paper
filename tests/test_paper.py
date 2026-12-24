import gzip
import io
import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).parent.parent))
import ai
import paper
import translate
from render import render_page

NOW = datetime(2026, 12, 24, 12, tzinfo=timezone.utc)
RSS = b"""<rss><channel><title>Feed</title>
<item><title>New &amp; good</title><link>https://a.test/1</link><pubDate>Thu, 24 Dec 2026 10:00:00 +0000</pubDate>
<description>&lt;p&gt;Hello &lt;b&gt;world&lt;/b&gt;&lt;/p&gt;</description></item>
<item><title>Old</title><link>https://a.test/2</link><pubDate>Mon, 21 Dec 2026 10:00:00 +0000</pubDate></item>
<item><title>Bad link</title><link>javascript:alert(1)</link><pubDate>Thu, 24 Dec 2026 10:00:00 +0000</pubDate></item>
</channel></rss>"""
YOUTUBE = b"""<feed xmlns="http://www.w3.org/2005/Atom" xmlns:media="http://search.yahoo.com/mrss/">
<entry><title>Video</title><link rel="alternate" href="https://y.test/v"/><published>2026-12-24T09:00:00+00:00</published>
<media:group><media:thumbnail url="https://y.test/t.jpg"/><media:description>About it</media:description></media:group>
</entry></feed>"""


def story(n, source="S"):
    return {"source": source, "title": f"T{n}", "url": f"https://a.test/{n}", "date": NOW,
            "excerpt": "Body", "image": ""}


class PaperTest(unittest.TestCase):
    def test_rss(self):
        items = paper.parse_feed(RSS, "A")
        self.assertEqual([s["title"] for s in items], ["New & good", "Old"])
        self.assertEqual(items[0]["excerpt"], "Hello world")

    def test_malformed_feed_is_repaired(self):
        bad = RSS.replace(b"<rss>", b'<rss xmlns:a="x"xmlns:b="y">').replace(b"Old", b"Old & new")
        self.assertEqual(paper.parse_feed(bad, "A")[1]["title"], "Old & new")

    def test_compressed_reply(self):
        with patch("urllib.request.urlopen", lambda *a, **k: io.BytesIO(gzip.compress(RSS))):
            self.assertEqual(paper.fetch("https://a.test"), RSS)

    def test_youtube(self):
        s = paper.parse_feed(YOUTUBE, "Y")[0]
        self.assertEqual((s["image"], s["excerpt"]), ("https://y.test/t.jpg", "About it"))

    def collect(self, fetch, seen=()):
        with patch.object(paper, "read_sources", lambda: iter([("A", "a"), ("B", "b")])), \
                patch.object(paper, "fetch", fetch):
            return paper.collect(NOW, 36, set(seen))

    def test_window_and_duplicates(self):
        self.assertEqual([s["title"] for s in self.collect(lambda u: RSS)], ["New & good"])
        self.assertEqual(self.collect(lambda u: RSS, ["https://a.test/1"]), [])

    def test_one_source_down(self):
        def fetch(u):
            if u == "a":
                raise OSError("down")
            return RSS
        self.assertEqual(len(self.collect(fetch)), 1)

    def test_all_sources_down(self):
        def fetch(u):
            raise OSError("down")
        with self.assertRaises(SystemExit):
            self.collect(fetch)

    def test_picks_are_validated(self):
        ok = {"id": 1, "title": "标题", "summary": "摘要", "url": "https://evil.test"}
        got = paper.apply_picks({"stories": [ok, ok, {"id": 99, "title": "x", "summary": "y"}]}, [story(0), story(1)], 7)
        self.assertEqual([(s["title"], s["url"]) for s in got], [("标题", "https://a.test/1")])

    def test_only_one_video_pick(self):
        reply = {"stories": [{"id": i, "title": "t", "summary": "s", "best": i > 0} for i in range(3)]}
        got = paper.apply_picks(reply, [story(0), story(1), story(2)], 7)
        self.assertEqual([s["best"] for s in got], [False, True, False])

    def test_ai_failure_still_prints(self):
        cfg = {"story_count": 3, "language": "中文", "ai": {"provider": "claude-code"}}
        with patch.object(ai, "ask_json", side_effect=RuntimeError("limit")):
            got, note = paper.pick([story(0, "A"), story(1, "A"), story(2, "B")], cfg)
        self.assertEqual([s["title"] for s in got], ["T0", "T2", "T1"])
        self.assertTrue(note)

    def test_json_reply(self):
        reply = '<think>{no}</think>```json\n{"stories": []}\n```'
        with patch.dict(ai.PROVIDERS, {"x": lambda p, c: reply}):
            self.assertEqual(ai.ask_json("", {"provider": "x"}), {"stories": []})

    def test_page_is_escaped(self):
        s = {**story(0), "title": "<script>x</script>", "summary": "ok"}
        self.assertNotIn("<script>", render_page("P", NOW, [s], "", ""))

    def test_save_link(self):
        s = {**story(0), "title": 'A & "B"', "summary": "ok"}
        page = render_page("P", NOW, [s], "", "", "https://lib.test/")
        self.assertIn("https://lib.test/#save?url=https%3A%2F%2Fa.test%2F0&amp;title=A+%26+%22B%22", page)
        self.assertNotIn("#save?", render_page("P", NOW, [s], "", ""))

    def test_article_text(self):
        long = "This paragraph is long enough to be kept."
        page = f"<main><nav><p>{long} menu</p></nav><p>{long[:20]}<a>{long[20:]}</a></p></main>"
        self.assertEqual(translate.extract(page), [long])

    def test_translation_count(self):
        cfg = {"language": "中文", "ai": {}}
        with patch.object(ai, "ask_json", return_value={"lines": ["一"]}), self.assertRaises(ValueError):
            translate.translate(["a", "b"], cfg)


if __name__ == "__main__":
    unittest.main()
