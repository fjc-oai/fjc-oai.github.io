"""Offline smoke tests, including the boundaries of the publishable tree."""
import re
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from urllib.parse import urlsplit
from xml.etree import ElementTree

from src.build import ROOT, build, export_pages


class SiteTest(TestCase):
    def setUp(self):
        work = TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name).resolve()
        self.src = self.root / "src"
        for folder in ["content", "static", "templates"]:
            shutil.copytree(ROOT / "src" / folder, self.src / folder)
        self.out = self.root / "public"

    def test_pages_and_feed(self):
        posts = build(self.root)
        home = (self.out / "index.html").read_text(encoding="utf-8")
        for p in posts:
            self.assertIn('href="' + p.path + '"', home)
        feed = ElementTree.parse(self.out / "feed.xml")
        links = [x.attrib["href"] for x in feed.findall("{*}entry/{*}link")]
        self.assertEqual(links, [p.path for p in posts])
        for page in self.out.rglob("*.html"):
            text = page.read_text(encoding="utf-8")
            self.assertEqual(text.count("<h1"), 1, page)
            for ref in re.findall(r'(?:href|src)="(.*?)"', text):
                link = urlsplit(ref)
                if link.netloc or link.scheme or not link.path:
                    continue
                base = self.out if ref.startswith("/") else page.parent
                dest = (base / link.path.lstrip("/")).resolve()
                self.assertTrue(dest.is_relative_to(self.out), (page, ref))
                self.assertTrue(dest.is_file() or (dest / "index.html").is_file(), (page, ref))

    def test_pages_export(self):
        posts = build(self.root)
        export_pages(self.root)
        for generated in self.out.rglob("*"):
            if generated.is_file():
                mirror = self.root / generated.relative_to(self.out)
                self.assertEqual(generated.read_bytes(), mirror.read_bytes(), mirror)
        path = posts[0].path
        (self.out / path).unlink()
        export_pages(self.root)
        self.assertFalse((self.root / path).exists())

    def test_sources_and_output_are_separate(self):
        source = self.src / "static/style.css"
        published = self.root / "static/style.css"
        source.write_text("/* changed by author */", encoding="utf-8")
        build(self.root)
        self.assertFalse(published.exists())
        export_pages(self.root)
        self.assertEqual(source.read_bytes(), published.read_bytes())
        published.write_text("/* stale generated file */", encoding="utf-8")
        build(self.root)
        export_pages(self.root)
        self.assertEqual(published.read_text(encoding="utf-8"), "/* changed by author */")
        self.assertEqual(source.read_bytes(), published.read_bytes())
        self.assertFalse((self.out / "src").exists())
        self.assertFalse(list(self.out.rglob("*.md")))

    def test_simple_home_and_about(self):
        build(self.root)
        home = (self.out / "index.html").read_text(encoding="utf-8")
        about = (self.out / "about/index.html").read_text(encoding="utf-8")
        self.assertIn("<h1>Jiacheng Feng</h1>", home)
        self.assertNotIn("wordmark", home)
        self.assertNotIn("fjc.name", home)
        self.assertIn('href="about/index.html">About Me</a>', home)
        for item in ["I work on", "github.com/fjc-oai", "github.com/fmars", "linkedin.com", "mailto:"]:
            self.assertNotIn(item, home)
            self.assertIn(item, about)

    def test_grouped_index_and_chronological_neighbors(self):
        posts = build(self.root)
        home = (self.out / "index.html").read_text(encoding="utf-8")
        paths = sorted((p.path for p in posts), reverse=True)
        self.assertEqual(home.count('class="entries"'), 2)
        self.assertEqual(re.findall(r'<h2[^>]*>(.*?)</h2>', home), ["Retros", "Thoughts"])
        groups = re.findall(r'<ul class="entries">(.*?)</ul>', home, re.S)
        for section, group in zip(["reviews", "notes"], groups):
            expected = sorted((p.path for p in posts if p.section == section), reverse=True)
            self.assertEqual(re.findall(r'href="(thoughts/[^"]+)"', group), expected)
        archive = (self.out / "essays/index.html").read_text(encoding="utf-8")
        for path in paths:
            self.assertIn('href="../' + path + '"', archive)
        for i, path in enumerate(paths):
            page = (self.out / path).read_text(encoding="utf-8")
            self.assertNotIn('class="meta"', page)
            for index, direction in [(i-1, "Newer"), (i+1, "Older")]:
                if 0 <= index < len(paths):
                    match = re.search(r'href="([^"]+)"><small>' + direction, page)
                    self.assertIsNotNone(match)
                    self.assertEqual((self.out / path).parent.joinpath(match[1]).resolve(),
                                     self.out / paths[index])

    def test_publish_move_withdraw(self):
        note = self.src / "content/notes/test-entry.md"
        article = "---\ntitle: 测试文章\ndate: 2027-01-02\nvisibility: public\npublished: true\n---\n\nTest-only body"
        note.write_text(article, encoding="utf-8")
        post = next(p for p in build(self.root) if p.title == "测试文章")
        url = self.out / post.path
        self.assertTrue(url.is_file())
        review = note.rename(self.src / "content/reviews/test-entry.md")
        build(self.root)
        self.assertTrue(url.is_file())
        self.assertIn("测试文章", (self.out / "reviews/index.html").read_text(encoding="utf-8"))
        self.assertNotIn("测试文章", (self.out / "notes/index.html").read_text(encoding="utf-8"))
        review.write_text(article.replace("published: true", "published: false"), encoding="utf-8")
        build(self.root)
        self.assertFalse(url.exists())

    def test_unapproved_content_never_appears(self):
        for label, settings in {
            "private": "visibility: private\npublished: true",
            "unapproved": "visibility: public",
            "missing": "published: true",
            "draft": "visibility: public\npublished: false",
        }.items():
            path = self.src / "content/notes" / (label + ".md")
            path.write_text(f"---\ntitle: HIDDEN\ndate: 2026-01-01\n{settings}\n---\n\nHIDDEN")
        (self.src / "static/HIDDEN.jpg").write_text("HIDDEN")
        build(self.root)
        for file in self.out.rglob("*"):
            if file.is_file():
                self.assertNotIn(b"HIDDEN", file.read_bytes(), file)

    def test_deduplicate_before_overwrite(self):
        posts = build(self.root)
        item = posts[0]
        target = self.out / item.path
        original = target.read_bytes()
        other = "notes" if item.section != "notes" else "reviews"
        (self.src / f"content/{other}/" / (target.stem + ".md")).write_text(
            f"---\ntitle: Duplicate\ndate: {item.day}\nvisibility: public\npublished: true\n---\n\nTest")
        with self.assertRaisesRegex(ValueError, "Duplicate article URL"):
            build(self.root)
        self.assertEqual(original, target.read_bytes())
