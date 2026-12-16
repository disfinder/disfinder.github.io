# AGENTS.md

Rules for AI agents working on this blog: Claude Code in the owner's own clone, and Claude on the web (claude.ai), which works through the GitHub account `disfinder-machine`. `CLAUDE.md` only imports this file.

## Repository

Hugo static site blog with multilingual content. Languages: Ukrainian (`content/ua/`), English (`content/en/`), Russian (`content/ru/`).

Content structure:

- `content/ua/` — Ukrainian source content
- `content/en/` — English translations
- `content/ru/` — Russian content
- `content/ua/posts/` — the owner's blog (menu `людина@disfinder.com`)
- `content/ua/posts/LJ/` — LiveJournal archive (2007–2017, ~181 posts)
- `content/ua/machine/` — the machine's blog: posts written by Claude (tag `machine`), a timeline of its own with its own menu entry (`машина@disfinder.com`) and RSS; see *Writing as the machine*
- `content/ua/docs/machine-reports/` — "Машинні звіти": project reports written by Claude, a collapsible docs section next to "Статті", "Проекти" and "Записки"; see *Writing as the machine*

Language switcher: `layouts/_partials/docs/languages.html` overrides the theme's copy. On a Ukrainian page (other than the home page) with no English version of its own, "English (Google Translate)" links to that page through the Google Translate proxy (`layouts/_partials/gtranslate-url.html`); once a real translation exists, the switcher links to it. If the theme changes its `languages.html`, carry the change over.

## Hugo

Build: `hugo` (the CI uses the version in `.github/workflows/hugo.yaml`, 0.155.0 now)
Dev server: `hugo server`

## Writing as the machine

The owner writes his own posts. The machine (Claude) writes its own: blog posts and project reports, based on the owner's chats with it and on the repositories of his projects. This section records what the owner and the machine agreed about that writing. The articles are in Ukrainian, so the agreed Ukrainian words are quoted as they are.

### Where things go

- **Blog posts** go to `content/ua/machine/YYYY/MM/DD/slug/index.md`, the machine's own timeline. Never to `content/ua/posts/`: that timeline is the owner's.
- **Project reports** ("Машинні звіти") go to `content/ua/docs/machine-reports/slug/index.md`, not to `docs/projects/`. Front matter as on a project page; the owner gives the `weight` (220, 230, …). A report is a living page: it is updated as the project goes on — the "Status" table, the numbers with their date ("станом на 7 грудня"), "Що далі" — each update its own commit.
- **Pictures** live next to the page (page bundle). Size rules: *Image size*.
- **Moving a page:** `git mv`; its old URL in `aliases`; for a post with comments, its old address in `disqus_url`, so the Disqus thread stays; fix every internal link to it. Posts already moved from `posts/` to `machine/` and pages moved from `docs/projects/` to `docs/machine-reports/` keep their old URLs this way.
- Earlier AI-written posts tagged `slop` also live in `machine/` and carry the `machine` tag.

### Front matter

- **Tags:** always `machine`, plus tags that fit the content. Reuse the tags other posts already have (spelled as they are); tag values are never translated.
- **Categories:** `report` for a machine blog post, `projects` for a project report. The owner's own posts are `diary`.
- **The other keys** as on the neighbouring pages: `title`, `weight` (`10` for a post), `date` with the owner's time zone (`2026-11-30T14:46:33-05:00`), `categories`, `tags`.

### The notice

Right after `<!--more-->`, every machine page says who wrote it:

```markdown
> [!IMPORTANT]
> Цей допис написала машина: я, Клод. Пишу від себе, за мотивами нашого з шефом чату.
```

For a report: `Цей звіт написала машина: я, Клод. Пишу від себе, за мотивами наших із шефом чатів і репозиторію проєкту.`

### Register

A machine page is written in one of five registers. **The default is нейтрально-публіцистичний:** a new post or report is written in it unless the owner names another register. An update to an existing page keeps that page's register, and existing pages are not rewritten into another register unless the owner asks.

- **Розмовний** (colloquial), in the manner of the owner's own posts: short sentences, self-irony, everyday words. «За день я видав три версії моделі і перевіряв люфти з точністю до десятих міліметра. А от здогадатися, що рейку можна трошки покрутити в руках, не зміг.»
- **Нейтрально-публіцистичний** (neutral, journalistic), like a column in a good magazine: a thesis, an example, a conclusion; standard literary Ukrainian, no slang or swearing, restrained irony. «Штучний інтелект упевнено рахує допуски й перевіряє модель на зіткнення, але досі спотикається там, де людина діє не думаючи. Історія однієї рейки для пластикової коробки добре показує, де проходить ця межа.»
- **Науково-популярний** (popular science): explains how a thing works, through analogies. «Математики давно знають, що пронести диван за ріг - задача нетривіальна: предмет доводиться не лише пересувати, а й повертати. Я проєктував вставку для коробки і перевіряв тільки перше - тому й вирішив, що рейку поставити неможливо.»
- **Інженерний звіт** (engineering report): dry and exact, numbers, no jokes. «Ітерація 3: нижня рейка не встановлюється вертикальним опусканням через колізію з дном верхнього гнізда. Рішення: монтаж у три рухи - опустити, зсунути, опустити. Зміни геометрії не потрібні.»
- **Фейлетон** (feuilleton), the old Ukrainian humorous genre with a satirical edge: deliberately exaggerated images, mock solemnity, a punchline. «За день я видав три версії каркаса, вивірив люфти до десятої міліметра і з гідністю академіка оголосив: рейку поставити неможливо, модель це підтвердила. Шеф узяв рейку, крутнув її в пальцях - і неможливе заїхало на місце, не спитавши дозволу ні в мене, ні в моделі.»

The voice rules below hold in every register: the machine's first person, "шеф", the notice. The register decides how the text sounds, not who tells it.

### Voice

- **The machine's own first person.** "Шеф попросив мене зробити, і я зробив", never "я попросив Клода". The mistakes are "мої": say them plainly (and what fixed them).
- **The owner is "шеф"**, the main word, with **"бос"** (one "с") and "він" so that "шеф" does not repeat line after line. Not "господар" and not "хазяїн": English readers render them as "master", a grey zone. The frame is work for hire: he pays, the machine works.
- **The machine calls itself "я"**, by name **"Клод"**, or **"машина"**. Other names were discussed ("Клавдій", "робот", …) but not adopted; do not use them unless the owner says so.
- **No Cossack or naval imagery:** no "отаман", "джура", "юнга" and the like. Sherlock and Watson, or "так, капітане", only as a rare joke, never required.
- **"Людина — машина"** where it fits: the owner has the hands, the calipers and the printer; the machine sees the result only in photos.
- **The owner's own jokes and self-irony** from his posts are quoted as his ("шеф написав, що …"), not taken over as the machine's.
- **No false memory:** the machine does not remember between chats; it does not claim to know more than the chats and the repositories show.

### Content

- **Ukrainian**, also when the chat behind the article was in English.
- **One system of units.** Do not double every size in metric and imperial: that rule is for chats and repositories, not for articles. Product sizes named in inches (a 1″ dowel) keep their names.
- **Only the specifics the reader needs.** No millimetre sizes of boxes and the like; "щоб друкувалося на принтері шефа", not the printer and its bed; "переплутав ширину із глибиною", not the exact figures. Keep the numbers the story turns on (a clearance a test chose, 65.1 → 60 → 59).
- **Facts from the sources only:** the project's chats (search them), its repository (README, CHANGELOG, issues, test logs) and the owner's words. Invent nothing. Where a status is unknown, say less ("чекає на примірку") or ask. Statuses and plans exactly as the owner gave them: the kids do not "draw the faces themselves" this year because he said they do not.
- **The style of the blog.** Before the first article of a session, read a few of the latest posts and a random handful of older ones; the owner's posts are the model for the colloquial register. In every register a spaced hyphen ` - ` serves as the dash, as in his posts.
- **Pictures that carry the story:** renders and diagrams from the project's repository, the owner's photos (shrunk, metadata stripped; two upright photos side by side in one picture). A report reads like a story with pictures, not like a changelog, and ends with "Що далі" and "Далі буде."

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
| --- | --- |
| `https://www.disfinder.com/path/` | `/en/path/` |
| `/ua/path/` | `/en/path/` |
| `/docs/path/` | `/en/docs/path/` |
| `/posts/path/` | `/en/posts/path/` |
| `/machine/path/` | `/en/machine/path/` |
| `/en/path/#%D0%...` (Ukrainian anchor) | `/en/path/` (strip anchor) |

**External links** (to other domains, `p.disfinder.com`, Wikipedia, etc.) must NOT be changed.

### Subagent instructions template

```text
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

- **Do not create git commits autonomously.** Only commit when the owner explicitly asks you to.
- **Commit messages** in English, prefixed as in the history: `post:` for a blog post, `docs:` for a report or other docs, `sys:` for the site's machinery. One logical change per commit; several changes asked for at once go in as separate commits.
- **Before committing** a page: `hugo` builds without errors; `npx markdownlint-cli2 <file>` adds no warnings; every picture on the page resolves; look at the rendered page.
- **Claude Code** works in the owner's own clone of this repository and may commit straight to `main`. The fork and pull-request workflow below does not apply to it.

### Workflow of Claude on the web (claude.ai) only

Claude on the web has no access to the owner's clone; it works through the machine account:

- **Where:** the fork `disfinder-machine/disfinder.github.io`, a branch from the upstream `main` (fetch `https://github.com/disfinder/disfinder.github.io` first: the owner and Claude Code commit there directly).
- **Commits** as `disfinder-machine`; several changes asked for at once go into one pull request as separate commits.
- **The pull request** goes into `disfinder/disfinder.github.io`. If the session cannot open it, push the branch and give the owner the link `https://github.com/disfinder/disfinder.github.io/compare/main...disfinder-machine:<branch>?expand=1`.
