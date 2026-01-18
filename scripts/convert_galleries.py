#!/usr/bin/env python3
"""
Convert Movable Type galleries to Hugo page bundles.

Each gallery becomes a page bundle with images as page resources.
Uses only Python standard library (no external dependencies).
"""
import os
import re
import shutil
from html.parser import HTMLParser
from datetime import datetime
from pathlib import Path
import html

SOURCE_DIR = Path("/Users/glenhunter/Workspace/GlenHunter/GlenHunter.ca (MT)/gallery")
OUTPUT_DIR = Path("/Users/glenhunter/Workspace/glenhunter.ca/content/galleries")


class GalleryTitleParser(HTMLParser):
    """Extract title from gallery index.html."""

    def __init__(self):
        super().__init__()
        self.title = ""
        self._in_title = False

    def handle_starttag(self, tag, attrs):
        if tag == "title":
            self._in_title = True

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False

    def handle_data(self, data):
        if self._in_title:
            self.title = data.strip()


def parse_gallery_date(folder_name: str) -> datetime:
    """Parse date from YYYYMMDD folder name."""
    try:
        return datetime.strptime(folder_name[:8], "%Y%m%d")
    except ValueError:
        return datetime(2002, 1, 1)


def extract_title(index_path: Path, folder_name: str) -> str:
    """Extract title from gallery index.html or generate from date."""
    if index_path.exists():
        try:
            with open(index_path, "r", encoding="utf-8", errors="replace") as f:
                content = f.read()
            parser = GalleryTitleParser()
            parser.feed(content)
            if parser.title:
                # Clean up "Gallery - " prefix
                title = parser.title
                if title.startswith("Gallery - "):
                    title = title[10:]
                return title
        except Exception:
            pass

    # Fallback: generate title from date
    date = parse_gallery_date(folder_name)
    return date.strftime("%B %d, %Y")


def find_images(gallery_dir: Path) -> list:
    """Find all images in gallery, preferring Images/ subfolder."""
    images = []

    # Look in Images/ subfolder first
    images_dir = gallery_dir / "Images"
    if not images_dir.exists():
        # Try with date prefix (e.g., 20020805-Images)
        for d in gallery_dir.iterdir():
            if d.is_dir() and d.name.endswith("-Images"):
                images_dir = d
                break

    if images_dir.exists():
        for img in sorted(images_dir.iterdir()):
            if img.suffix.lower() in (".jpg", ".jpeg", ".png", ".gif"):
                images.append(img)
    else:
        # Fallback: look for images in root gallery folder
        for img in sorted(gallery_dir.iterdir()):
            if img.is_file() and img.suffix.lower() in (".jpg", ".jpeg", ".png", ".gif"):
                images.append(img)

    return images


def convert_gallery(gallery_dir: Path) -> bool:
    """Convert a single gallery to Hugo page bundle."""
    folder_name = gallery_dir.name

    # Skip non-date folders
    if not re.match(r"\d{8}", folder_name):
        return False

    date = parse_gallery_date(folder_name)
    title = extract_title(gallery_dir / "index.html", folder_name)
    images = find_images(gallery_dir)

    if not images:
        print(f"  SKIP: {folder_name} (no images found)")
        return False

    # Create output directory
    output_path = OUTPUT_DIR / folder_name
    output_path.mkdir(parents=True, exist_ok=True)

    # Copy images
    for img in images:
        dest = output_path / img.name
        shutil.copy2(img, dest)

    # Create index.md
    title_escaped = title.replace('"', '\\"')
    frontmatter = f"""---
title: "{title_escaped}"
date: {date.strftime("%Y-%m-%dT12:00:00-07:00")}
type: gallery
---

Photos from {title}.
"""

    with open(output_path / "index.md", "w", encoding="utf-8") as f:
        f.write(frontmatter)

    print(f"  {folder_name}: {len(images)} images -> {output_path.name}/")
    return True


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # Find all YYYYMMDD directories
    gallery_dirs = sorted(
        d for d in SOURCE_DIR.iterdir()
        if d.is_dir() and re.match(r"\d{8}", d.name)
    )

    print(f"Found {len(gallery_dirs)} galleries to convert")

    converted = 0
    for gallery_dir in gallery_dirs:
        try:
            if convert_gallery(gallery_dir):
                converted += 1
        except Exception as e:
            print(f"  ERROR: {gallery_dir.name}: {e}")

    print(f"\nConverted {converted} galleries")


if __name__ == "__main__":
    main()
