# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a Hugo static site documenting the construction of an off-grid, passive solar, straw bale house in Ontario. Content was migrated from Movable Type and Expression Engine archives.

## Commands

```bash
# Development server (with drafts)
hugo server -D

# Build for production
hugo --gc --minify

# Build with garbage collection
hugo --gc
```

## Architecture

### Theme
Uses `pehtheme` (TailwindCSS-based) with custom layout overrides in `/layouts/`:
- `layouts/partials/header.html` - Custom header with horizontal navigation
- `layouts/index.html` - Homepage with hero, topic cards, explore section
- `layouts/galleries/` - Gallery list and single templates
- `layouts/posts/` - Archive list and post templates
- `layouts/house/` - House section templates
- `layouts/shortcodes/gallery.html` - Embeds gallery images in posts

### Content Structure
- `content/posts/` - Blog posts (246 posts, 2002-2009), named `YYYY-MM-DD-slug.md`
- `content/galleries/` - Photo galleries as page bundles, named by date `YYYYMMDD/`
- `content/house/` - Static pages about the house (straw-bale, off-grid, passive-solar)

### Gallery System
Galleries are Hugo page bundles with images as page resources. Posts embed galleries using:
```
{{</* gallery "YYYYMMDD" */>}}
```

Gallery IDs are date-based (e.g., `20091028`). The shortcode looks up `/galleries/{id}` and displays a thumbnail grid.

### Migration Scripts (`/scripts/`)
- `convert_atom_posts.py` - Converts MT Atom XML export to Hugo markdown
- `migrate_ee_galleries.py` - Maps EE numeric gallery IDs to date-based Hugo galleries
- `convert_galleries.py` - Converts MT gallery folders to Hugo page bundles

### Source Archives (not in repo)
- `~/Workspace/GlenHunter/GlenHunter.ca (MT)/` - Original Movable Type archive
- `~/Workspace/GlenHunter/glenhunter.ca (EE)/` - Expression Engine archive with `mt_atom.xml` and numeric gallery folders

### Deployment
GitHub Actions (`.github/workflows/deploy.yml`) builds and deploys to GitHub Pages on push to main.
