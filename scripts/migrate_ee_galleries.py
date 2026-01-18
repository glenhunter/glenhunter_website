#!/usr/bin/env python3
"""
Migrate EE galleries (numeric IDs) to Hugo (date-based IDs).
Maps galleries by matching image filenames.
"""

import os
import shutil
import re
from pathlib import Path

EE_GALLERY_DIR = Path("/Users/glenhunter/Workspace/GlenHunter/glenhunter.ca (EE)/gallery")
HUGO_GALLERY_DIR = Path("/Users/glenhunter/Workspace/glenhunter.ca/content/galleries")

# Mapping from date-based ID to expected image filename patterns
# Extracted from mt_atom.xml references
DATE_TO_IMAGES = {
    "20080329": ["climbing", "declan", "gilalone", "gilcrashes", "glendeclan", "glengil", "hilltop"],
    "20080406": ["dadjointing", "goodboards", "kiln", "roughwood"],
    "20080413": ["declanasleep", "finalclamping", "glueup", "jointing", "planing"],
    "20080420": ["endvise", "logging"],
    "20080511": ["jp_brokenblade", "towertilting", "truck_rope"],
    "20080707": ["bench", "lumber", "milling"],
    "20080726": ["deck"],
    "20080731": ["washout"],
    "20081208": ["declan", "meter", "panels"],
    "20090101": ["sledding"],
    "20090112": ["fitting", "gilhammers", "progress", "stage", "taping"],
    "20090716": ["cash", "ceiling_ash", "rainbow", "sandbox"],
    "20091028": ["unimog", "ceiling2", "ceiling3", "joanne", "junglegym", "phil"],
}

def find_ee_gallery_for_date(date_id, image_patterns):
    """Find EE gallery that contains images matching the patterns."""
    for ee_dir in EE_GALLERY_DIR.iterdir():
        if not ee_dir.is_dir() or ee_dir.name.startswith('.'):
            continue

        files = [f.name.lower() for f in ee_dir.iterdir() if f.is_file()]

        # Check if any pattern matches files in this directory
        for pattern in image_patterns:
            pattern_lower = pattern.lower()
            if any(pattern_lower in f for f in files):
                return ee_dir

    return None

def copy_gallery(ee_dir, date_id):
    """Copy EE gallery to Hugo content folder with date-based ID."""
    hugo_dir = HUGO_GALLERY_DIR / date_id

    if hugo_dir.exists():
        print(f"  Skipping {date_id} - already exists")
        return False

    hugo_dir.mkdir(parents=True, exist_ok=True)

    # Create index.md
    index_content = f'''---
title: "Gallery {date_id}"
date: {date_id[:4]}-{date_id[4:6]}-{date_id[6:8]}
---
'''
    (hugo_dir / "index.md").write_text(index_content)

    # Copy only original images (no __large, __medium, __thumb suffix)
    copied = 0
    for f in ee_dir.iterdir():
        if not f.is_file():
            continue
        name = f.name.lower()
        # Skip any file with size suffix
        if '__large' in name or '__medium' in name or '__thumb' in name:
            continue
        # Only copy jpg files
        if name.endswith('.jpg'):
            shutil.copy2(f, hugo_dir / f.name)
            copied += 1

    print(f"  Copied {copied} images to {date_id}")
    return True

def main():
    print("Migrating EE galleries to Hugo...")

    for date_id, patterns in DATE_TO_IMAGES.items():
        print(f"\nLooking for {date_id} (patterns: {patterns[:3]}...)")
        ee_dir = find_ee_gallery_for_date(date_id, patterns)

        if ee_dir:
            print(f"  Found: EE gallery {ee_dir.name}")
            copy_gallery(ee_dir, date_id)
        else:
            print(f"  NOT FOUND")

if __name__ == '__main__':
    main()
