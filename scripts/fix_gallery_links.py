#!/usr/bin/env python3
"""
Fix gallery links in posts to use the gallery shortcode.

Converts:
  [text](gallery/20020925/index.html)
  [text](gallery/20020925/)
To:
  {{</* gallery "20020925" */>}}
"""
import re
from pathlib import Path

POSTS_DIR = Path("/Users/glenhunter/Workspace/glenhunter.ca/content/posts")

# Pattern to match gallery links
GALLERY_LINK_PATTERN = re.compile(
    r'\[([^\]]+)\]\(gallery/(\d{8})[^)]*\)',
    re.IGNORECASE
)


def fix_post(post_path: Path) -> bool:
    """Fix gallery links in a single post. Returns True if modified."""
    content = post_path.read_text(encoding="utf-8")

    matches = list(GALLERY_LINK_PATTERN.finditer(content))
    if not matches:
        return False

    # Replace each match with shortcode
    new_content = content
    for match in reversed(matches):  # Reverse to preserve positions
        gallery_id = match.group(2)
        shortcode = f'{{{{< gallery "{gallery_id}" >}}}}'
        new_content = new_content[:match.start()] + shortcode + new_content[match.end():]

    post_path.write_text(new_content, encoding="utf-8")
    return True


def main():
    posts = list(POSTS_DIR.glob("*.md"))
    modified = 0

    for post in posts:
        if fix_post(post):
            print(f"  Fixed: {post.name}")
            modified += 1

    print(f"\nModified {modified} posts")


if __name__ == "__main__":
    main()
