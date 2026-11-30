"""Shrink blog images in place so the published site stays well under the 1 GB GitHub Pages limit.

- resize to at most --max px on the long edge (never enlarges)
- re-encode: JPEG at --quality, PNG through pngquant; strip metadata (EXIF, GPS)
- convert opaque photo-PNGs to JPG and rewrite their links in markdown
- replace a file only if it gets at least --min-gain % smaller, and never quantize or convert
  a palette PNG again unless it is resized, so re-running changes nothing

With no paths, processes images that are new, modified or staged according to git.
Nothing under an --exclude path is changed: no images, and no links in its files
(a PNG linked from there stays PNG).
Requires ImageMagick 7 and pngquant: brew install imagemagick pngquant
"""

from __future__ import annotations

import argparse
import hashlib
import re
import shutil
import struct
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

from plumbum import CommandNotFound, ProcessExecutionError, local

IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png"}
JPG_SUFFIXES = (".jpg", ".JPG", ".jpeg", ".JPEG")
SRGB_PROFILE = Path("/System/Library/ColorSync/Profiles/sRGB Profile.icc")
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
PNG_PALETTE = 3  # IHDR colour type of an indexed PNG, which is what pngquant writes
DEFAULT_LANGUAGE = "ua"  # hugo.yaml defaultContentLanguage, served without a /ua prefix
SITE_URL = rb"(?:https?://(?:www\.)?disfinder\.com)?"
LINK_DIRS = ("content", "layouts")
LINK_SUFFIXES = {".md", ".html"}

# A link target ends at one of these characters (or at the end of the file);
# a path character right before it means it is the tail of a longer path.
LINK_END = rb"(?=[)\"'\s?#]|\Z)"
PATH_CHAR = rb"[A-Za-z0-9._/%\x80-\xff-]"


@dataclass
class Settings:
    max_px: int
    quality: int
    min_gain: int
    min_bytes: int
    convert_ratio: int
    dry_run: bool


def find_tool(name: str):
    try:
        return local[name]
    except CommandNotFound:
        sys.exit(f"shrink-images: {name} not found (brew install imagemagick pngquant)")


def human(size: int) -> str:
    return f"{size / 1048576:.1f}M" if size >= 1048576 else f"{size // 1024}K"


def as_bytes(path: Path) -> bytes:
    return path.as_posix().encode()


class Shrinker:
    def __init__(self, settings: Settings, cache_dir: Path, excludes: list[Path]):
        self.s = settings
        self.cache_dir = cache_dir
        # Part of the cache key, so a cache made by an older version of this script is not reused
        self.script_hash = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()[:12]
        self.excludes = excludes
        self.magick = find_tool("magick")
        self.pngquant = find_tool("pngquant")
        self.changed: list[Path] = []
        self.seen = self.shrunk = self.converted = self.errors = 0
        self.bytes_before = self.bytes_after = 0
        self._link_files: dict[Path, bytes] | None = None

    @property
    def tag(self) -> str:
        return "[dry] " if self.s.dry_run else ""

    def is_excluded(self, path: Path) -> bool:
        return any(path == e or e in path.parents for e in self.excludes)

    def process(self, path: Path) -> None:
        suffix = path.suffix.lower()
        if suffix not in IMAGE_SUFFIXES or not path.is_file() or self.is_excluded(path):
            return
        size = path.stat().st_size
        if size < self.s.min_bytes:
            return
        self.seen += 1
        try:
            encoded = self.encode(path)
        except ProcessExecutionError as e:
            self.errors += 1
            print(f"error    {path}: {e.stderr.strip() or e}", file=sys.stderr)
            return
        if "jpg" in encoded and suffix == ".png" and self.can_rename(path):
            rewrites = self.link_rewrites(path, path.with_suffix(".jpg"))
            blocked = [f for f in rewrites if self.is_excluded(f)]
            if not blocked:
                self.convert(path, encoded["jpg"], size, rewrites)
                return
            print(f"{self.tag}keep-png {path}  linked from excluded {blocked[0]}", flush=True)
        self.replace(path, encoded["png" if suffix == ".png" else "jpg"], size)

    def encode(self, path: Path) -> dict[str, Path]:
        """Encode each distinct image once: EN copies of UA images reuse the result and stay byte-identical.

        Returns the encoded files by format; a PNG gets a "jpg" entry only when it is worth converting.
        """
        s = self.s
        key = hashlib.sha256(path.read_bytes()).hexdigest()
        base = self.cache_dir / f"{key}-{self.script_hash}-{s.max_px}-{s.quality}-{s.convert_ratio}"
        png, jpg, decision = (Path(f"{base}.{ext}") for ext in ("png", "jpg", "kind"))

        if path.suffix.lower() != ".png":
            if not jpg.exists():
                self.encode_jpg(path, jpg, self.profile_args(path))
            return {"jpg": jpg}

        if not decision.exists():
            profile = self.profile_args(path)
            quantized = self.is_quantized(path)
            self.encode_png(path, png, profile, quantize=not quantized)
            convert = not quantized and self.is_opaque(path)
            if convert:
                self.encode_jpg(path, jpg, profile)
                convert = jpg.stat().st_size * 100 <= png.stat().st_size * s.convert_ratio
            decision.write_text("jpg" if convert else "png")
        if decision.read_text() == "jpg":
            return {"png": png, "jpg": jpg}
        return {"png": png}

    def profile_args(self, path: Path) -> list[str]:
        # Convert to sRGB before stripping, otherwise wide-gamut images (iPhone Display P3) shift colour.
        profiles = self.magick("identify", "-format", "%[profiles]", f"{path}[0]")
        if "icc" in profiles and SRGB_PROFILE.exists():
            return ["-profile", str(SRGB_PROFILE)]
        return []

    def is_opaque(self, path: Path) -> bool:
        return self.magick("identify", "-format", "%[opaque]", f"{path}[0]").strip() == "True"

    def encode_jpg(self, src: Path, dst: Path, profile: list[str]) -> None:
        # -auto-orient must come before -strip, or phone photos lose their rotation and end up sideways.
        tmp = dst.with_name(f"tmp-{dst.name}")
        self.magick(
            f"{src}[0]", "-auto-orient", *profile, "-resize", f"{self.s.max_px}x{self.s.max_px}>", "-strip",
            "-quality", str(self.s.quality), "-sampling-factor", "4:2:0", "-interlace", "JPEG", str(tmp),
        )
        tmp.replace(dst)

    def encode_png(self, src: Path, dst: Path, profile: list[str], quantize: bool) -> None:
        resized = dst.with_name(f"resized-{dst.name}")
        quantized = dst.with_name(f"tmp-{dst.name}")
        self.magick(
            f"{src}[0]", *profile, "-resize", f"{self.s.max_px}x{self.s.max_px}>", "-strip",
            "-define", "png:exclude-chunks=date,time", str(resized),
        )
        rc = 1
        if quantize:
            # pngquant exits non-zero when it can't reach the quality floor or the result isn't smaller.
            rc, _, _ = self.pngquant.run(
                ["--quality=65-90", "--skip-if-larger", "--strip", "--force", "--output", str(quantized), "--", str(resized)],
                retcode=None,
            )
        (quantized if rc == 0 else resized).replace(dst)
        resized.unlink(missing_ok=True)

    def is_quantized(self, path: Path) -> bool:
        """A palette PNG within --max: pngquant's own output, or a graphic saved that way.

        Such a PNG is neither quantized again nor converted to JPG. pngquant uses the fewest colours that
        reach --quality relative to its input, so feeding it its own output drops more colours every run
        (amazon.png: 163 -> 81); and a palette image is a graphic, where JPEG only adds artifacts.
        """
        with path.open("rb") as f:
            header = f.read(26)
        if header[:8] != PNG_SIGNATURE or header[12:16] != b"IHDR":
            return False
        width, height, _, colour_type = struct.unpack(">IIBB", header[16:26])
        return colour_type == PNG_PALETTE and max(width, height) <= self.s.max_px

    @staticmethod
    def can_rename(path: Path) -> bool:
        """Links can only be rewritten under content/<lang>/ and static/, and the new name must be free."""
        parts = path.parts
        in_site = (parts[0] == "content" and len(parts) > 2) or parts[0] == "static"
        return in_site and not any(path.with_suffix(s).exists() for s in JPG_SUFFIXES)

    def worth_it(self, before: int, after: int) -> bool:
        return after * 100 <= before * (100 - self.s.min_gain)

    def report(self, action: str, label: str, before: int, after: int) -> None:
        print(f"{self.tag}{action:<8} {label}  {human(before)} -> {human(after)}", flush=True)
        self.shrunk += 1
        self.bytes_before += before
        self.bytes_after += after

    def replace(self, path: Path, encoded: Path, size: int) -> None:
        new_size = encoded.stat().st_size
        if not self.worth_it(size, new_size):
            return
        self.report("shrink", str(path), size, new_size)
        if not self.s.dry_run:
            shutil.copyfile(encoded, path)
        self.changed.append(path)

    def convert(self, png: Path, encoded: Path, size: int, rewrites: dict[Path, bytes]) -> None:
        jpg = png.with_suffix(".jpg")
        new_size = encoded.stat().st_size
        if not self.worth_it(size, new_size):
            return
        self.report("convert", f"{png} -> {jpg.name}", size, new_size)
        self.converted += 1
        if not self.s.dry_run:
            shutil.copyfile(encoded, jpg)
            png.unlink()
        self.changed += [png, jpg]
        for link_file, text in rewrites.items():
            self._link_files[link_file] = text
            if not self.s.dry_run:
                link_file.write_bytes(text)
            print(f"{self.tag}  links    {link_file}", flush=True)
            self.changed.append(link_file)

    def link_files(self) -> dict[Path, bytes]:
        if self._link_files is None:
            self._link_files = {
                p: p.read_bytes()
                for d in LINK_DIRS
                if Path(d).is_dir()
                for p in sorted(Path(d).rglob("*"))
                if p.suffix in LINK_SUFFIXES and p.is_file()
            }
        return self._link_files

    def link_rewrites(self, old: Path, new: Path) -> dict[Path, bytes]:
        """New contents of every file whose links must follow the renamed image. Link styles used on the site:

        - relative to the markdown file: ![](image.png), ![](img/image.png)
        - site-absolute: /posts/2020/06/08/img01.png, /en/posts/..., https://www.disfinder.com/...
        - img-thumb-cap shortcode argument, relative to <lang>/static/img/images/ (same language only)
        """
        if old.parts[0] == "static":
            root, lang = Path("static"), b""
        else:
            root = Path(*old.parts[:2])
            lang = rb"(?:/ua)?" if old.parts[1] == DEFAULT_LANGUAGE else b"/" + old.parts[1].encode()
        rel, new_rel = old.relative_to(root), new.relative_to(root)
        new_rel_b = as_bytes(new_rel)
        absolute = re.compile(rb"(?<=[(\"'\s])(" + SITE_URL + lang + rb"/)" + re.escape(as_bytes(rel)) + LINK_END)

        shortcode = None
        if root.parts[0] == "content" and rel.parts[:3] == ("static", "img", "images"):
            arg, new_arg = as_bytes(Path(*rel.parts[3:])), as_bytes(Path(*new_rel.parts[3:]))
            shortcode = (re.compile(rb'(?<=")' + re.escape(arg) + rb'(?=")'), new_arg)

        name = old.name.encode()
        rewrites = {}
        for file, text in self.link_files().items():
            if name not in text:
                continue
            new_text = absolute.sub(lambda m: m.group(1) + new_rel_b, text)
            if file.parent in old.parents:
                r, nr = as_bytes(old.relative_to(file.parent)), as_bytes(new.relative_to(file.parent))
                relative = re.compile(rb"(?<!" + PATH_CHAR + rb")((?:\./)?)" + re.escape(r) + LINK_END)
                new_text = relative.sub(lambda m: m.group(1) + nr, new_text)
            if shortcode and root in file.parents:
                new_text = shortcode[0].sub(lambda m: shortcode[1], new_text)
            if new_text != text:
                rewrites[file] = new_text
        return rewrites

    def summary(self) -> None:
        print(
            f"shrink-images: {self.shrunk} of {self.seen} images over {human(self.s.min_bytes)} changed "
            f"({self.converted} PNG -> JPG), {human(self.bytes_before)} -> {human(self.bytes_after)}"
            + (f", {self.errors} errors" if self.errors else "")
        )


def git_changed_images(git) -> list[Path]:
    out = git("ls-files", "-z", "--modified", "--others", "--exclude-standard", "--", "content", "static")
    out += git("diff", "-z", "--cached", "--name-only", "--diff-filter=AM", "--", "content", "static")
    return sorted({Path(p) for p in out.split("\0") if p})


def repo_path(p: str, root: Path) -> Path:
    """A path argument (relative to the current directory) as a path relative to the repo root."""
    try:
        return Path(p).resolve().relative_to(root)
    except ValueError:
        sys.exit(f"shrink-images: {p} is outside the repository")


def expand(paths: list[str], root: Path, tracked_only: bool, git) -> list[Path]:
    """Turn file/directory arguments into repo-relative files."""
    files: list[Path] = []
    for p in paths:
        if not Path(p).exists():
            sys.exit(f"shrink-images: {p} does not exist")
        rel = repo_path(p, root)
        full = root / rel
        if tracked_only:
            out = git("-C", str(root), "ls-files", "-z", "--", rel.as_posix() if rel.parts else ".")
            files += [Path(f) for f in out.split("\0") if f]
        elif full.is_file():
            files.append(rel)
        else:
            files += sorted(f.relative_to(root) for f in full.rglob("*") if f.is_file())
    return list(dict.fromkeys(files))


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("paths", nargs="*", help="image files or directories (default: new/modified/staged images)")
    p.add_argument("-n", "--dry-run", action="store_true", help="report what would change, write nothing")
    p.add_argument("--tracked", action="store_true", help="only process files tracked by git")
    p.add_argument("--exclude", action="append", default=[], metavar="PATH",
                   help="leave everything under PATH untouched, including links in its files; repeatable")
    p.add_argument("--max", type=int, default=2000, help="max long edge in px (default: %(default)s)")
    p.add_argument("--quality", type=int, default=82, help="JPEG quality (default: %(default)s)")
    p.add_argument("--min-gain", type=int, default=10,
                   help="replace only if at least this %% smaller (default: %(default)s)")
    p.add_argument("--min-kb", type=int, default=200, help="leave smaller files alone (default: %(default)s)")
    p.add_argument("--convert-ratio", type=int, default=50,
                   help="PNG -> JPG only if the JPG is at most this %% of the best PNG (default: %(default)s)")
    p.add_argument("--changed-list", type=Path, help="append every changed path to this file")
    p.add_argument("--cache", type=Path, help="keep encoded images here, so a real run after a dry run is fast")
    return p.parse_args()


def main() -> int:
    args = parse_args()
    git = find_tool("git")
    try:
        root = Path(git("rev-parse", "--show-toplevel").strip())
    except ProcessExecutionError:
        sys.exit("shrink-images: not inside a git repository")

    # Resolve everything relative to the caller's directory before moving to the repo root.
    files = expand(args.paths, root, args.tracked, git) if args.paths else None
    excludes = [repo_path(p, root) for p in args.exclude]
    changed_list = args.changed_list.resolve() if args.changed_list else None
    cache = args.cache.resolve() if args.cache else None
    local.cwd.chdir(root)
    if files is None:
        files = git_changed_images(git)

    settings = Settings(
        max_px=args.max,
        quality=args.quality,
        min_gain=args.min_gain,
        min_bytes=args.min_kb * 1024,
        convert_ratio=args.convert_ratio,
        dry_run=args.dry_run,
    )
    with tempfile.TemporaryDirectory() as tmp:
        cache_dir = cache or Path(tmp)
        cache_dir.mkdir(parents=True, exist_ok=True)
        shrinker = Shrinker(settings, cache_dir, excludes)
        for f in files:
            shrinker.process(f)

    shrinker.summary()
    if changed_list:
        with changed_list.open("a") as fh:
            fh.writelines(f"{p}\n" for p in shrinker.changed)
    return 1 if shrinker.errors else 0


if __name__ == "__main__":
    sys.exit(main())
