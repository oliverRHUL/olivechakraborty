#!/usr/bin/env python3

import argparse
import re
import shutil
from pathlib import Path
from html import escape, unescape


ROOT = Path(__file__).resolve().parent
ARTICLES_DIR = ROOT / "articles"
INDEX_FILE = ROOT / "articles.html"


def extract(pattern, content, default=""):
    match = re.search(
        pattern, content, re.IGNORECASE | re.DOTALL
    )

    if not match:
        return default

    return unescape(
        re.sub(r"<[^>]+>", "", match.group(1)).strip()
    )


def add_article(source, tags):

    source = Path(source).expanduser().resolve()

    if not source.is_file():
        raise SystemExit(f"File not found: {source}")

    if source.suffix.lower() != ".html":
        raise SystemExit("Please provide an HTML file.")

    if not INDEX_FILE.exists():
        raise SystemExit("articles.html not found.")

    content = source.read_text(encoding="utf-8")

    # Extract article information

    title = extract(
        r"<h1\b[^>]*>(.*?)</h1>",
        content
    )

    description = extract(
        r'<meta\s+name="description"\s+content="([^"]*)"',
        content
    )

    label = extract(
        r'<span[^>]*class="page-label"[^>]*>(.*?)</span>',
        content,
        "Cryptography · Research Perspective"
    )

    metadata = extract(
        r'<p[^>]*class="article-meta"[^>]*>(.*?)</p>',
        content
    )

    if not title:
        raise SystemExit("Article title not found.")

    if not description:
        raise SystemExit("Article description not found.")

    # Separate category and article type

    parts = label.split("·", 1)

    category = parts[0].strip()

    article_type = (
        parts[1].strip()
        if len(parts) > 1
        else "Research Perspective"
    )

    date = metadata.split("·")[-1].strip()

    if not date:
        date = "December 2026"

    filename = source.name
    article_url = f"articles/{filename}"

    index_content = INDEX_FILE.read_text(encoding="utf-8")

    # Prevent duplicate entries

    if article_url in index_content:
        print(f"Article already exists: {title}")
        return

    # Locate the article grid

    grid = re.search(
        r'<div\b[^>]*class=["\'][^"\']*\b'
        r'(?:articles-grid|card-grid)\b[^"\']*["\'][^>]*>',
        index_content,
        re.IGNORECASE
    )

    if not grid:
        raise SystemExit("Article grid not found.")

    # Generate article tags

    tags_html = "\n".join(
        f"            <span>{escape(tag)}</span>"
        for tag in tags
    )

    # Generate article card

    card = f"""

        <!-- {escape(title)} -->

        <article class="card article-card reveal">

            <div class="article-category">
                {escape(category)}
            </div>

            <h3>
                <a href="{escape(article_url)}">
                    {escape(title)}
                </a>
            </h3>

            <div class="article-card-meta">
                {escape(date)} · {escape(article_type)}
            </div>

            <p>
                {escape(description)}
            </p>

            <div class="article-tags">
{tags_html}
            </div>

            <div class="article-card-footer">

                <a href="{escape(article_url)}"
                   class="btn btn-secondary">
                    Read Article &rarr;
                </a>

            </div>

        </article>

"""

    # Insert the card at the beginning of the grid

    position = grid.end()

    updated_index = (
        index_content[:position]
        + card
        + index_content[position:]
    )

    # Create backup

    backup = ROOT / "articles.html.bak"

    shutil.copy2(INDEX_FILE, backup)

    # Copy article into articles directory

    ARTICLES_DIR.mkdir(exist_ok=True)

    destination = ARTICLES_DIR / filename

    if source != destination.resolve():

        if destination.exists():
            if destination.read_bytes() != source.read_bytes():
                raise SystemExit(
                    f"Different file already exists: {destination}"
                )
        else:
            shutil.copy2(source, destination)

    # Update article listing

    INDEX_FILE.write_text(
        updated_index,
        encoding="utf-8"
    )

    print("\nArticle successfully added!")
    print(f"Title:       {title}")
    print(f"Category:    {category}")
    print(f"Type:        {article_type}")
    print(f"Date:        {date}")
    print(f"File:        {destination}")
    print(f"Tags:        {', '.join(tags)}")
    print(f"Backup:      {backup}")


if __name__ == "__main__":

    parser = argparse.ArgumentParser(
        description="Add an article to the website."
    )

    parser.add_argument(
        "file",
        help="Path to the article HTML file"
    )

    parser.add_argument(
        "--tags",
        nargs="+",
        default=[],
        help="Article topic tags"
    )

    args = parser.parse_args()

    add_article(args.file, args.tags)