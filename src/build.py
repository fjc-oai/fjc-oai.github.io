"""Build fjc.name from explicitly published Markdown. Python 3.11+."""
import argparse
import posixpath
import re
import shutil
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory

import markdown
from jinja2 import Environment, FileSystemLoader, StrictUndefined

ROOT = Path(__file__).resolve().parents[1]
SECTIONS = {"reviews": "Retros", "notes": "Thoughts"}
SITE = "https://fjc-oai.github.io"


@dataclass(frozen=True)
class Page:
    title: str
    path: str
    section: str
    body: str
    day: date | None = None


def read_page(source, section):
    if source.is_symlink() or source.parent.is_symlink():
        raise ValueError(f"Unexpected symlink: {source}")
    text = source.read_text(encoding="utf-8")
    if not text.startswith("---\n") or "\n---\n" not in text[4:]:
        raise ValueError(f"Missing metadata block: {source}")
    parser = markdown.Markdown(extensions=["meta", "fenced_code", "tables", "toc"])
    body = parser.convert(text)
    meta = parser.Meta
    if meta.get("visibility") != ["public"] or meta.get("published") != ["true"]:
        return None
    if meta.keys() - {"title", "date", "visibility", "published"} or any(
        len(values) != 1 for values in meta.values()
    ):
        raise ValueError(f"Unknown or duplicate metadata: {source}")
    title = meta["title"][0]
    if not title or not body.strip():
        raise ValueError(f"Empty title or article: {source}")
    if section == "about":
        return Page(title, "about/index.html", section, body)
    day = date.fromisoformat(meta["date"][0])
    slug = source.stem.removeprefix(f"{day}-")
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug):
        raise ValueError(f"Use a lowercase, hyphenated filename: {source}")
    # Retain the old permalinks, including when moving a post between sections.
    path = f"thoughts/{day:%Y/%m/%d}/{slug}.html"
    return Page(title, path, section, body, day)


def build(root=ROOT):
    src = root / "src"
    content = src / "content"
    env = Environment(loader=FileSystemLoader(src / "templates"),
                      autoescape=True, undefined=StrictUndefined,
                      lstrip_blocks=True, keep_trailing_newline=True)
    env.globals.update(sections=SECTIONS, site=SITE)
    about = read_page(content / "about.md", "about")
    if not about:
        raise ValueError("About Me must be approved for publication.")
    posts = []
    for section in SECTIONS:
        for file in (content / section).glob("*.md"):
            if page := read_page(file, section):
                posts.append(page)
    # Match the original archive, including its tie-break for same-day posts.
    posts.sort(key=lambda p: (p.day, p.path), reverse=True)
    if len({p.path for p in posts}) != len(posts):
        raise ValueError("Duplicate article URL. Check dates and filenames.")

    with TemporaryDirectory(prefix=".build-", dir=root) as work:
        out = Path(work)
        # Public assets are explicitly listed. Never copy a working directory.
        for asset in ["style.css", "ring.svg", "favicon.svg",
                      "fonts/Fraunces_400Regular.ttf", "fonts/DMSans_400Regular.ttf",
                      "fonts/dm-sans-license.txt", "fonts/fraunces-license.txt"]:
            dest = out / "static" / asset
            source = src / "static" / asset
            if source.resolve() != source:
                raise ValueError(f"Unexpected symlink: {source}")
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, dest)

        def render(path, template, **data):
            def url(target):
                if path == "404.html":
                    return "/" + target
                return posixpath.relpath(target, posixpath.dirname(path) or ".")
            dest = out / path
            dest.parent.mkdir(parents=True, exist_ok=True)
            html = env.get_template(template).render(url=url, path=path, **data)
            dest.write_text(html, encoding="utf-8", newline="\n")

        render("index.html", "index.html", active="", posts=posts)
        render(about.path, "article.html", active="about", page=about, older=None, newer=None)
        for i, page in enumerate(posts):
            render(page.path, "article.html", active=page.section, page=page,
                   newer=posts[i-1] if i else None,
                   older=posts[i+1] if i+1 < len(posts) else None)
        # Former essays now appear in both groups. Keep the old URL usable.
        render("essays/index.html", "index.html", active="", posts=posts)
        for section in SECTIONS:
            render(f"{section}/index.html", "index.html", active=section,
                   posts=[p for p in posts if p.section == section])
        render("feed.xml", "feed.xml", posts=posts)
        render("404.html", "404.html", active="")
        # Swap in a clean tree to remove any previously published, now withdrawn files.
        public = root / "public"
        if public.exists():
            shutil.rmtree(public)
        out.rename(public)
    return posts


def export_pages(root=ROOT):
    """Publish only the generated tree, including the approved copies of static assets."""
    public = root / "public"
    # Only remove obsolete article output in the generator's dated URL space.
    for old in (root / "thoughts").glob("????/??/??/*.html"):
        if not (public / old.relative_to(root)).exists():
            old.unlink()
    for page in public.rglob("*"):
        if not page.is_file():
            continue
        target = root / page.relative_to(public)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(page, target)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pages", action="store_true", help="update the GitHub Pages files in main")
    args = parser.parse_args()
    posts = build()
    if args.pages:
        export_pages()
    print(f"Built {len(posts)} posts and {len(SECTIONS)} sections in public/")
