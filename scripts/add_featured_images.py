#!/usr/bin/env python3
"""
Add featured images to posts that reference galleries.
Uses the first image from the referenced gallery as the featured image.
"""

import os
import re
from pathlib import Path

POSTS_DIR = Path("/Users/glenhunter/Workspace/glenhunter.ca/content/posts")
GALLERIES_DIR = Path("/Users/glenhunter/Workspace/glenhunter.ca/content/galleries")

# Pattern to find gallery shortcode: {{< gallery "YYYYMMDD" >}}
GALLERY_PATTERN = re.compile(r'\{\{<\s*gallery\s+"(\d+)"\s*>\}\}')

def get_first_image(gallery_id):
    """Get the first image filename from a gallery directory."""
    gallery_dir = GALLERIES_DIR / gallery_id
    if not gallery_dir.exists():
        return None

    # Get all jpg files, sorted
    images = sorted([
        f.name for f in gallery_dir.iterdir()
        if f.is_file() and f.suffix.lower() in ['.jpg', '.jpeg', '.png', '.webp']
        and f.name != 'index.md'
    ])

    if images:
        return images[0]
    return None

def add_featured_image_to_post(post_path):
    """Add featured image to post front matter if it references a gallery."""
    content = post_path.read_text()

    # Check if already has an image field
    if re.search(r'^image:', content, re.MULTILINE):
        return False, "already has image"

    # Find gallery reference
    match = GALLERY_PATTERN.search(content)
    if not match:
        return False, "no gallery"

    gallery_id = match.group(1)
    first_image = get_first_image(gallery_id)

    if not first_image:
        return False, f"gallery {gallery_id} empty or missing"

    # Build the image path relative to site root
    image_path = f"/galleries/{gallery_id}/{first_image}"

    # Insert image field after the opening ---
    # Find the end of front matter (second ---)
    lines = content.split('\n')
    new_lines = []
    in_frontmatter = False
    frontmatter_count = 0
    inserted = False

    for line in lines:
        if line.strip() == '---':
            frontmatter_count += 1
            if frontmatter_count == 1:
                in_frontmatter = True
            elif frontmatter_count == 2:
                # Insert image before closing ---
                if not inserted:
                    new_lines.append(f'image: "{image_path}"')
                    inserted = True
                in_frontmatter = False
        new_lines.append(line)

    if inserted:
        post_path.write_text('\n'.join(new_lines))
        return True, f"added {image_path}"

    return False, "could not insert"

def main():
    print("Adding featured images to posts...")

    updated = 0
    skipped = 0

    for post_path in sorted(POSTS_DIR.glob("*.md")):
        success, reason = add_featured_image_to_post(post_path)
        if success:
            print(f"  ✓ {post_path.name}: {reason}")
            updated += 1
        else:
            skipped += 1

    print(f"\nDone: {updated} posts updated, {skipped} skipped")

if __name__ == '__main__':
    main()
