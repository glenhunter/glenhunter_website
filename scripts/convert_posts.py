#!/usr/bin/env python3
"""
Convert Movable Type HTML blog posts to Hugo Markdown.

Uses only Python standard library (no external dependencies).
"""
import os
import re
from html.parser import HTMLParser
from datetime import datetime
from pathlib import Path
import html
import unicodedata

SOURCE_DIR = Path("/Users/glenhunter/Workspace/GlenHunter/GlenHunter.ca (MT)/archives")
OUTPUT_DIR = Path("/Users/glenhunter/Workspace/glenhunter.ca/content/posts")


class MTPostParser(HTMLParser):
    """Parse Movable Type blog post HTML."""

    def __init__(self):
        super().__init__()
        self.title = ""
        self.date_str = ""
        self.content_parts = []
        self.posted_str = ""

        # State tracking
        self._in_title_tag = False
        self._in_date_div = False
        self._in_blogbody = False
        self._in_span_title = False
        self._in_posted = False
        self._in_paragraph = False
        self._current_tag = None
        self._skip_content = False

    def handle_starttag(self, tag, attrs):
        attrs_dict = dict(attrs)
        class_name = attrs_dict.get("class", "")

        if tag == "title":
            self._in_title_tag = True
        elif tag == "div" and class_name == "date":
            self._in_date_div = True
        elif tag == "div" and class_name == "blogbody":
            self._in_blogbody = True
        elif tag == "span" and class_name == "title" and self._in_blogbody:
            self._in_span_title = True
        elif tag == "span" and class_name == "posted":
            self._in_posted = True
            self._skip_content = True
        elif tag == "a" and attrs_dict.get("name") == "more":
            self._skip_content = True
        elif self._in_blogbody and not self._skip_content:
            if tag == "p":
                self._in_paragraph = True
            elif tag == "br":
                self.content_parts.append("\n")
            elif tag == "a":
                href = attrs_dict.get("href", "")
                self.content_parts.append(f"[")
                self._current_tag = ("a", href)
            elif tag in ("strong", "b"):
                self.content_parts.append("**")
            elif tag in ("em", "i"):
                self.content_parts.append("*")

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title_tag = False
        elif tag == "div" and self._in_date_div:
            self._in_date_div = False
        elif tag == "div" and self._in_blogbody:
            self._in_blogbody = False
        elif tag == "span" and self._in_span_title:
            self._in_span_title = False
        elif tag == "span" and self._in_posted:
            self._in_posted = False
        elif self._in_blogbody and not self._skip_content:
            if tag == "p":
                self._in_paragraph = False
                self.content_parts.append("\n\n")
            elif tag == "a" and self._current_tag and self._current_tag[0] == "a":
                href = self._current_tag[1]
                self.content_parts.append(f"]({href})")
                self._current_tag = None
            elif tag in ("strong", "b"):
                self.content_parts.append("**")
            elif tag in ("em", "i"):
                self.content_parts.append("*")

    def handle_data(self, data):
        if self._in_title_tag:
            self.title = data.strip()
        elif self._in_date_div:
            self.date_str = data.strip()
        elif self._in_span_title:
            pass  # Title already captured from <title> tag
        elif self._in_posted:
            self.posted_str = data.strip()
        elif self._in_blogbody and not self._skip_content and not self._in_span_title:
            text = data.strip()
            if text:
                self.content_parts.append(html.unescape(text))


def clean_title(title: str) -> str:
    """Remove 'Glen Hunter: ' prefix from title."""
    if title.startswith("Glen Hunter: "):
        return title[13:]
    return title


def parse_date(date_str: str, posted_str: str) -> datetime:
    """Parse date from Movable Type format."""
    # Try the date div first: "October 06, 2002"
    try:
        return datetime.strptime(date_str, "%B %d, %Y")
    except ValueError:
        pass

    # Try extracting from posted string: "Posted by Glen at October 06, 2002 07:17 PM"
    match = re.search(r"(\w+ \d{1,2}, \d{4})", posted_str)
    if match:
        try:
            return datetime.strptime(match.group(1), "%B %d, %Y")
        except ValueError:
            pass

    # Fallback
    return datetime(2002, 1, 1)


def slugify(text: str) -> str:
    """Create URL-friendly slug from text."""
    # Normalize unicode
    text = unicodedata.normalize("NFKD", text)
    text = text.encode("ascii", "ignore").decode("ascii")
    # Lowercase and replace spaces/punctuation
    text = text.lower()
    text = re.sub(r"[^\w\s-]", "", text)
    text = re.sub(r"[-\s]+", "-", text)
    return text.strip("-")


def convert_post(html_file: Path) -> dict:
    """Convert a single HTML post to markdown data."""
    with open(html_file, "r", encoding="utf-8", errors="replace") as f:
        content = f.read()

    parser = MTPostParser()
    parser.feed(content)

    title = clean_title(parser.title)
    date = parse_date(parser.date_str, parser.posted_str)
    body = "".join(parser.content_parts).strip()

    # Clean up extra whitespace
    body = re.sub(r"\n{3,}", "\n\n", body)

    return {
        "title": title,
        "date": date,
        "content": body,
        "original_file": html_file.name,
    }


def create_frontmatter(data: dict) -> str:
    """Generate Hugo YAML front matter."""
    title_escaped = data["title"].replace('"', '\\"')
    return f"""---
title: "{title_escaped}"
date: {data["date"].strftime("%Y-%m-%dT%H:%M:%S-07:00")}
draft: false
aliases:
  - /archives/{data["original_file"]}
tags:
  - off-grid
  - straw-bale
---

"""


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # Find numbered HTML files only (000XXX.html)
    html_files = sorted(SOURCE_DIR.glob("0*.html"))

    print(f"Found {len(html_files)} blog posts to convert")

    for html_file in html_files:
        try:
            data = convert_post(html_file)
            slug = slugify(data["title"]) or html_file.stem
            filename = f"{data['date'].strftime('%Y-%m-%d')}-{slug}.md"
            output_path = OUTPUT_DIR / filename

            with open(output_path, "w", encoding="utf-8") as f:
                f.write(create_frontmatter(data))
                f.write(data["content"])

            print(f"  {html_file.name} -> {filename}")

        except Exception as e:
            print(f"  ERROR: {html_file.name}: {e}")


if __name__ == "__main__":
    main()
