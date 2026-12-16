# CLAUDE.md

@AGENTS.md

How the machine writes blog posts and project reports here — where they go, the voice, the words agreed for the owner and for itself, the workflow — is in `AGENTS.md` (imported above).

## Repository

Hugo static site blog with multilingual content. Languages: Ukrainian (`content/ua/`), English (`content/en/`), Russian (`content/ru/`).

## Translation workflow

To translate all Ukrainian content to English, iterate over `content/ua/**/*.md`. For each file that has no corresponding `content/en/` counterpart, spawn **one foreground subagent** to translate it and write the result. Do this sequentially, one file at a time.

Find the next untranslated file:
```sh
find content/ua -name "*.md" | sort | while IFS= read -r ua; do
  en=$(echo "$ua" | sed 's|content/ua/|content/en/|')
  [ ! -f "$en" ] && echo "$ua" && break
done
```

Count remaining:
```sh
find content/ua -name "*.md" | sort | while IFS= read -r ua; do
  en=$(echo "$ua" | sed 's|content/ua/|content/en/|')
  [ ! -f "$en" ] && echo "$ua"
done | wc -l
```

### Translation rules for each file

- Keep all frontmatter keys intact (do not add or remove keys)
- Do **NOT** translate tag values
- **DO** translate `title`, `description`, and other descriptive frontmatter fields
- Translate the full body text (Ukrainian or Russian → English)
- Preserve all markdown formatting, image references, links, and code blocks exactly
- **Fix internal links** (see section below)

### Internal link rules

The site's `defaultContentLanguage` is `ua`. Links without a language prefix resolve to Ukrainian, so all internal links in `content/en/` files must use the `/en/` prefix.

**Fix these patterns:**

| Pattern in source | Correct in `content/en/` |
|---|---|
| `https://www.disfinder.com/path/` | `/en/path/` |
| `/ua/path/` | `/en/path/` |
| `/docs/path/` | `/en/docs/path/` |
| `/posts/path/` | `/en/posts/path/` |
| `/machine/path/` | `/en/machine/path/` |
| `/en/path/#%D0%...` (Ukrainian anchor) | `/en/path/` (strip anchor) |

**External links** (to other domains, `p.disfinder.com`, Wikipedia, etc.) must NOT be changed.

### Subagent instructions template

```
Read the file `content/ua/path/to/file.md`, translate it from Ukrainian (or Russian)
to English, then write the English version to `content/en/path/to/file.md`
(create directories as needed with Bash mkdir -p).

Rules:
- Keep all frontmatter keys intact
- Do NOT translate tag values
- DO translate title, description, and other descriptive frontmatter fields
- Translate the full body text
- Preserve all markdown formatting, image references, links, and code blocks exactly
- Fix internal links: absolute https://www.disfinder.com/path → /en/path,
  /ua/path → /en/path, /docs/path → /en/docs/path, /posts/path → /en/posts/path,
  /machine/path → /en/machine/path,
  strip Ukrainian URL-encoded anchors (#%D0%...) from internal links
- Do NOT change external links (other domains, p.disfinder.com, etc.)
```

### Permissions

`.claude/settings.json` auto-allows `Write(content/en/**)` and `Bash(*)` for subagents so no interactive approval is needed per file.

### Important lessons learned

- Use foreground agents (not background) — background agents cannot get interactive tool approval
- Use `sed 's|content/ua/|content/en/|'` for path substitution, not bash string replacement (which adds literal backslashes)
- Do NOT batch multiple files into one agent — one agent per file, sequentially
- Get the full file list once with `find`, then iterate from memory without re-running `find` between files
- Do NOT create Python scripts for file listing; use `find` in bash

## Image symlinks

Images live next to their Ukrainian source posts. The English versions need access to the same images. Instead of copying, create relative symlinks in `content/en/` pointing back to `content/ua/`.

### Create symlinks for all missing images

```sh
find content/ua -not -name "*.md" -type f -print0 | while IFS= read -r -d '' ua; do
  en=$(echo "$ua" | sed 's|content/ua/|content/en/|')
  if [ ! -e "$en" ] && [ ! -L "$en" ]; then
    mkdir -p "$(dirname "$en")"
    python3 -c "
import os, sys
ua, en = sys.argv[1], sys.argv[2]
rel = os.path.relpath(ua, os.path.dirname(en))
os.symlink(rel, en)
" "$ua" "$en"
  fi
done
```

The `content/en/static/img/images` directory is covered by a single directory-level symlink:
```sh
ln -s "../../../ua/static/img/images" "content/en/static/img/images"
```

### Check for broken symlinks

```sh
find content/en -type l | while read f; do [ ! -e "$f" ] && echo "BROKEN: $f"; done
```

## Image size

The published site must stay under GitHub Pages' 1 GB limit. `scripts/shrink_images/main.py` (uv project, plumbum) shrinks images in place:
- max 2000 px on the long edge, JPEG quality 82, PNG through pngquant
- metadata (EXIF/GPS) stripped
- opaque photo-PNGs converted to JPG, with their links in markdown rewritten

Requires `brew install imagemagick pngquant uv`. The top-level `static/` is never touched, and neither are links to it (`--exclude static` in the Makefile and hook). Add more exclusions with `--exclude PATH` (repeatable) or `make … EXCLUDE="path ..."`.

- `make shrink-images-install`: `uv sync`, and enables `.githooks/pre-commit`, which shrinks staged images on every commit
- `make shrink-images`: shrink new/changed images (per git status); `make shrink-images ARGS="-n ..."` for a dry run on given paths
- `make shrink-images-dry` / `make shrink-images-all`: all tracked images

For EN translations, shrink the UA images first (or commit them through the hook), then copy them to `content/en/`. A `.png` may have become a `.jpg`.

## Git

**Do not create git commits autonomously.** Only commit when the user explicitly asks you to.

## Hugo

Build: `hugo`
Dev server: `hugo server`

Content structure:
- `content/ua/` — Ukrainian source content
- `content/en/` — English translations
- `content/ru/` — Russian content
- `content/ua/posts/LJ/` — LiveJournal archive (2007–2017, ~181 posts)
- `content/ua/machine/` — machine-written blog posts (tag `machine`): a timeline of its own, separate from the human-written `posts/`, with its own menu entry (машина@disfinder.com) and RSS. New machine posts go to `content/ua/machine/YYYY/MM/DD/slug/`. Posts moved here from `posts/` keep their old URL in `aliases` and their Disqus thread in `disqus_url`
- `content/ua/docs/machine-reports/` — "Машинні звіти": project write-ups by the machine, a collapsible docs section next to "Статті", "Проекти" and "Записки", same front matter as a project page. New machine-written project pages go here, not to `docs/projects/`; pages moved here from `docs/projects/` keep their old URL in `aliases`

Language switcher: `layouts/_partials/docs/languages.html` overrides the theme's copy. On a Ukrainian page (other than the home page) with no English version of its own, "English (Google Translate)" links to that page through the Google Translate proxy (`layouts/_partials/gtranslate-url.html`); once a real translation exists, the switcher links to it. If the theme changes its `languages.html`, carry the change over.
