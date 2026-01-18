#!/usr/bin/env python3
"""
Convert Movable Type Atom XML export to Hugo markdown posts.
Uses only standard library - no external dependencies.
"""

import xml.etree.ElementTree as ET
import os
import re
from datetime import datetime
from html import unescape

# Atom namespace
ATOM_NS = {'atom': 'http://www.w3.org/2005/Atom'}

SOURCE_FILE = '/Users/glenhunter/Workspace/GlenHunter/glenhunter.ca (EE)/mt_atom.xml'
OUTPUT_DIR = '/Users/glenhunter/Workspace/glenhunter.ca/content/posts'

def slugify(text):
    """Convert text to URL-friendly slug."""
    text = text.lower()
    text = re.sub(r'[^\w\s-]', '', text)
    text = re.sub(r'[-\s]+', '-', text)
    return text.strip('-')

def html_to_markdown(html):
    """Convert HTML to Markdown using regex replacements."""
    if not html:
        return ''

    text = html

    # Unescape HTML entities
    text = unescape(text)

    # Remove gallery div blocks entirely - we'll add shortcodes for these
    text = re.sub(r'<div id="gallery">.*?</div>\s*(?:</div>)?', '', text, flags=re.DOTALL | re.IGNORECASE)

    # Also remove standalone caption divs
    text = re.sub(r'<div[^>]*class="caption"[^>]*>.*?</div>', '', text, flags=re.DOTALL | re.IGNORECASE)

    # Convert links: <a href="url">text</a> -> [text](url)
    text = re.sub(r'<a[^>]*href="([^"]*)"[^>]*>(.*?)</a>', r'[\2](\1)', text, flags=re.DOTALL)

    # Convert images: <img src="url" alt="text" /> -> ![text](url)
    text = re.sub(r'<img[^>]*src="([^"]*)"[^>]*alt="([^"]*)"[^>]*/?\s*>', r'![\2](\1)', text)
    text = re.sub(r'<img[^>]*alt="([^"]*)"[^>]*src="([^"]*)"[^>]*/?\s*>', r'![\1](\2)', text)
    text = re.sub(r'<img[^>]*src="([^"]*)"[^>]*/?\s*>', r'![](\1)', text)

    # Convert headers
    text = re.sub(r'<h1[^>]*>(.*?)</h1>', r'# \1\n\n', text, flags=re.DOTALL)
    text = re.sub(r'<h2[^>]*>(.*?)</h2>', r'## \1\n\n', text, flags=re.DOTALL)
    text = re.sub(r'<h3[^>]*>(.*?)</h3>', r'### \1\n\n', text, flags=re.DOTALL)
    text = re.sub(r'<h4[^>]*>(.*?)</h4>', r'#### \1\n\n', text, flags=re.DOTALL)

    # Convert emphasis
    text = re.sub(r'<strong[^>]*>(.*?)</strong>', r'**\1**', text, flags=re.DOTALL)
    text = re.sub(r'<b[^>]*>(.*?)</b>', r'**\1**', text, flags=re.DOTALL)
    text = re.sub(r'<em[^>]*>(.*?)</em>', r'*\1*', text, flags=re.DOTALL)
    text = re.sub(r'<i[^>]*>(.*?)</i>', r'*\1*', text, flags=re.DOTALL)

    # Convert lists
    text = re.sub(r'<li[^>]*>(.*?)</li>', r'- \1\n', text, flags=re.DOTALL)
    text = re.sub(r'</?[ou]l[^>]*>', '\n', text)

    # Convert blockquotes
    text = re.sub(r'<blockquote[^>]*>(.*?)</blockquote>', lambda m: '\n'.join('> ' + line for line in m.group(1).strip().split('\n')) + '\n\n', text, flags=re.DOTALL)

    # Convert paragraphs and line breaks
    text = re.sub(r'<p[^>]*>', '\n\n', text)
    text = re.sub(r'</p>', '\n\n', text)
    text = re.sub(r'<br\s*/?>', '\n', text)

    # Remove remaining HTML tags
    text = re.sub(r'<[^>]+>', '', text)

    # Remove inline gallery images (we use shortcodes instead)
    # Pattern: ![alt](http://www.glenhunter.ca/gallery/...)
    text = re.sub(r'\[?\s*!\[[^\]]*\]\([^)]*glenhunter\.ca/gallery/[^)]+\)\s*\]?\([^)]*\)?', '', text)
    # Also simpler form without link wrapper
    text = re.sub(r'!\[[^\]]*\]\([^)]*glenhunter\.ca/gallery/[^)]+\)', '', text)

    # Clean up whitespace
    text = re.sub(r'\n{3,}', '\n\n', text)
    text = re.sub(r'[ \t]+', ' ', text)
    text = re.sub(r' +\n', '\n', text)

    return text.strip()

def extract_gallery_ids(html):
    """Extract gallery IDs from HTML content."""
    # Look for gallery references like /gallery/20091028/
    pattern = r'/gallery/(\d{8})/'
    matches = re.findall(pattern, html)
    return list(dict.fromkeys(matches))  # Preserve order, remove duplicates

def parse_atom_feed(filepath):
    """Parse Atom XML and extract entries."""
    tree = ET.parse(filepath)
    root = tree.getroot()

    entries = []
    for entry in root.findall('atom:entry', ATOM_NS):
        title_el = entry.find('atom:title', ATOM_NS)
        title = title_el.text if title_el is not None and title_el.text else 'Untitled'

        published = entry.find('atom:published', ATOM_NS)
        if published is not None and published.text:
            date = datetime.strptime(published.text, '%Y-%m-%dT%H:%M:%SZ')
        else:
            date = datetime.now()

        content = entry.find('atom:content', ATOM_NS)
        html_content = ''
        if content is not None and content.text:
            html_content = content.text

        # Get categories/tags
        categories = []
        for cat in entry.findall('atom:category', ATOM_NS):
            term = cat.get('term')
            if term:
                categories.append(term)

        # Get the original URL for alias
        link = entry.find('atom:link[@rel="alternate"]', ATOM_NS)
        original_url = None
        if link is not None:
            href = link.get('href', '')
            if href.startswith('http://www.glenhunter.ca'):
                original_url = href.replace('http://www.glenhunter.ca', '')

        entries.append({
            'title': title,
            'date': date,
            'html_content': html_content,
            'categories': categories,
            'original_url': original_url
        })

    return entries

def write_hugo_post(entry, output_dir):
    """Write a single Hugo post."""
    slug = slugify(entry['title'])
    if not slug:
        slug = 'untitled'

    # Extract gallery references before converting
    gallery_ids = extract_gallery_ids(entry['html_content'])

    # Convert HTML to Markdown
    markdown_content = html_to_markdown(entry['html_content'])

    # Add gallery shortcodes at the end if galleries were found
    if gallery_ids:
        markdown_content += '\n\n'
        for gid in gallery_ids:
            markdown_content += f'{{{{< gallery "{gid}" >}}}}\n\n'

    # Build front matter
    title_escaped = entry['title'].replace('"', '\\"')
    front_matter = f'''---
title: "{title_escaped}"
date: {entry['date'].strftime('%Y-%m-%dT%H:%M:%S')}
draft: false
'''

    if entry['categories']:
        tags = ', '.join(f'"{cat}"' for cat in entry['categories'])
        front_matter += f"tags: [{tags}]\n"

    if entry['original_url']:
        front_matter += f'aliases:\n  - "{entry["original_url"]}"\n'

    front_matter += "---\n\n"

    # Create filename with date prefix
    date_str = entry['date'].strftime('%Y-%m-%d')
    filename = f"{date_str}-{slug}.md"
    filepath = os.path.join(output_dir, filename)

    # Handle duplicate filenames
    counter = 1
    base_slug = slug
    while os.path.exists(filepath):
        slug = f"{base_slug}-{counter}"
        filename = f"{date_str}-{slug}.md"
        filepath = os.path.join(output_dir, filename)
        counter += 1

    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(front_matter)
        f.write(markdown_content)

    return filename, gallery_ids

def main():
    print(f"Parsing {SOURCE_FILE}...")
    entries = parse_atom_feed(SOURCE_FILE)
    print(f"Found {len(entries)} entries")

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # Remove old posts first
    existing = [f for f in os.listdir(OUTPUT_DIR) if f.endswith('.md')]
    if existing:
        print(f"Removing {len(existing)} existing posts...")
        for f in existing:
            os.remove(os.path.join(OUTPUT_DIR, f))

    all_galleries = set()
    converted = 0

    for entry in entries:
        try:
            filename, galleries = write_hugo_post(entry, OUTPUT_DIR)
            all_galleries.update(galleries)
            converted += 1
            if converted % 25 == 0:
                print(f"  Converted {converted} posts...")
        except Exception as e:
            print(f"  ERROR processing '{entry['title']}': {e}")

    print(f"\nConverted {converted} posts total")
    print(f"Gallery references found: {len(all_galleries)}")

if __name__ == '__main__':
    main()
