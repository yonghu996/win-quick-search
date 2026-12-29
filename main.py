"""Search a Windows folder recursively by file name or file content.

Uses only the Python standard library. The first scan of a folder is
saved to .win-quick-search-index.json in the current directory so later
searches of the same folder do not walk the disk again.
"""

import argparse
import json
import os
import re
import sys
from datetime import datetime

CACHE_FILE = ".win-quick-search-index.json"

SKIP_DIRS = {
    "windows",
    "program files",
    "program files (x86)",
    "programdata",
    "$recycle.bin",
    "system volume information",
    "recovery",
}

TEXT_EXTENSIONS = {
    ".txt", ".md", ".py", ".json", ".csv", ".log", ".ini", ".cfg",
    ".xml", ".html", ".css", ".js", ".ts", ".java", ".c", ".cpp",
    ".h", ".sh", ".bat", ".ps1", ".yml", ".yaml", ".toml",
}
MAX_CONTENT_SIZE = 5 * 1024 * 1024


def parse_size(value):
    """Parse sizes like 1024, 10KB, 5MB or 1GB into bytes."""
    match = re.fullmatch(r"\s*(\d+(?:\.\d+)?)\s*(B|KB|MB|GB)?\s*", value, re.IGNORECASE)
    if not match:
        raise argparse.ArgumentTypeError(f"invalid size: {value!r} (try 1024, 10KB, 5MB)")
    number = float(match.group(1))
    unit = (match.group(2) or "B").upper()
    factor = {"B": 1, "KB": 1024, "MB": 1024 ** 2, "GB": 1024 ** 3}[unit]
    return int(number * factor)


def format_size(size):
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024 or unit == "GB":
            if unit == "B":
                return f"{size} B"
            return f"{size:.1f} {unit}"
        size /= 1024


def scan_folder(root, exclude=()):
    """Walk root with os.scandir and return a list of file records.

    Folders whose name matches SKIP_DIRS or any name in exclude
    (case-insensitive) are not entered.
    """
    skip = SKIP_DIRS | {name.lower() for name in exclude}
    records = []
    stack = [root]
    while stack:
        current = stack.pop()
        try:
            with os.scandir(current) as entries:
                for entry in entries:
                    try:
                        if entry.is_dir(follow_symlinks=False):
                            if entry.name.lower() not in skip:
                                stack.append(entry.path)
                        elif entry.is_file(follow_symlinks=False):
                            stat = entry.stat(follow_symlinks=False)
                            records.append({
                                "path": entry.path,
                                "name": entry.name,
                                "size": stat.st_size,
                                "modified": stat.st_mtime,
                            })
                    except OSError:
                        continue
        except OSError:
            continue
    return records


def load_index(root, rebuild, exclude=()):
    """Return cached records for root, rescanning when needed."""
    if not rebuild and os.path.isfile(CACHE_FILE):
        try:
            with open(CACHE_FILE, "r", encoding="utf-8") as handle:
                cache = json.load(handle)
            same_root = os.path.normcase(cache.get("root", "")) == os.path.normcase(root)
            same_exclude = cache.get("exclude", []) == sorted(
                name.lower() for name in exclude)
            if same_root and same_exclude:
                # Drop entries for files deleted since the cache was built.
                files = [r for r in cache.get("files", [])
                         if os.path.isfile(r.get("path", ""))]
                return files, True
        except (OSError, ValueError):
            pass
    records = scan_folder(root, exclude)
    try:
        with open(CACHE_FILE, "w", encoding="utf-8") as handle:
            json.dump({"root": root,
                       "exclude": sorted(name.lower() for name in exclude),
                       "files": records}, handle, ensure_ascii=False)
    except OSError as error:
        print(f"Warning: could not write index cache: {error}", file=sys.stderr)
    return records, False


def search_content(path, needle):
    """Yield (line_number, line) for lines containing needle.

    Only known text extensions are read, files over 5 MB are skipped,
    and files containing null bytes are treated as binary and skipped.
    """
    if os.path.splitext(path)[1].lower() not in TEXT_EXTENSIONS:
        return
    try:
        if os.path.getsize(path) > MAX_CONTENT_SIZE:
            return
        with open(path, "rb") as handle:
            raw = handle.read()
    except OSError:
        return
    if b"\x00" in raw:
        return
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = raw.decode("gb18030", errors="ignore")
    lowered = needle.lower()
    for number, line in enumerate(text.splitlines(), start=1):
        if lowered in line.lower():
            yield number, line.strip()[:200]


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Search a folder recursively by file name or content."
    )
    parser.add_argument("folder", help="folder to search")
    parser.add_argument("keyword", nargs="?", default="",
                        help="text to match in file names (optional with --content)")
    parser.add_argument("--ext", help="only match this extension, e.g. .pdf")
    parser.add_argument("--min-size", type=parse_size, help="minimum size, e.g. 10KB")
    parser.add_argument("--max-size", type=parse_size, help="maximum size, e.g. 5MB")
    parser.add_argument("--exclude", action="append", default=[], metavar="NAME",
                        help="skip folders with this name (repeatable), "
                             "e.g. --exclude node_modules --exclude dist")
    parser.add_argument("--rebuild-index", action="store_true",
                        help="ignore the cache and rescan the folder")
    parser.add_argument("--limit", type=int, default=50,
                        help="maximum number of results to print (default: 50)")
    parser.add_argument("--content", metavar="TEXT",
                        help="search inside text files for TEXT "
                             "(txt/md/py/json/csv/log etc., up to 5 MB per file)")
    args = parser.parse_args(argv)

    root = os.path.abspath(args.folder)
    if not os.path.isdir(root):
        print(f"Error: not a folder: {args.folder}", file=sys.stderr)
        return 2
    if args.limit < 1:
        print("Error: --limit must be at least 1", file=sys.stderr)
        return 2
    if not args.keyword and not args.content:
        parser.error("give a file name keyword, --content TEXT, or both")

    ext = None
    if args.ext:
        ext = args.ext.lower()
        if not ext.startswith("."):
            ext = "." + ext

    records, from_cache = load_index(root, args.rebuild_index, args.exclude)
    keyword = args.keyword.lower()
    matches = []
    for record in records:
        name = record.get("name", "")
        if keyword not in name.lower():
            continue
        if ext and not name.lower().endswith(ext):
            continue
        size = record.get("size", 0)
        if args.min_size is not None and size < args.min_size:
            continue
        if args.max_size is not None and size > args.max_size:
            continue
        matches.append(record)
    matches.sort(key=lambda item: item.get("path", "").lower())

    source = "cache" if from_cache else "fresh scan"
    if args.content:
        total = 0
        shown = 0
        for record in matches:
            for number, snippet in search_content(record["path"], args.content):
                total += 1
                if shown < args.limit:
                    print(f"{record['path']}:{number}: {snippet}")
                    shown += 1
        print(f"\n{total} matching line(s) in {root} ({source}), "
              f"showing {shown}.")
        return 0

    for record in matches[:args.limit]:
        modified = datetime.fromtimestamp(record.get("modified", 0))
        stamp = modified.strftime("%Y-%m-%d %H:%M:%S")
        print(f"{record['path']}  {format_size(record.get('size', 0))}  {stamp}")
    print(f"\n{len(matches)} match(es) in {root} ({source}), "
          f"showing {min(len(matches), args.limit)}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
