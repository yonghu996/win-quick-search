# win-quick-search

Fast local file search for Windows folders, with a lightweight index cache.

## Why I made this

I often know part of a file name but not which subfolder it ended up in. Sometimes I only remember a word inside the file. Clicking through folders in Explorer is slow, and Windows search does not always look where I expect it to. This is a small command-line tool that searches one folder recursively, by file name or by file content, and prints the matches. Nothing fancy.

It only uses the Python standard library, so there is nothing to install besides Python itself.

## Features

- Recursive search by file name keyword (case-insensitive)
- Full-text content search with `--content` in text files (txt, md, py, json, csv, log, and similar)
- Filter by extension with `--ext`
- Filter by file size with `--min-size` and `--max-size`
- Index cache saved as JSON (`.win-quick-search-index.json`) so repeated searches in the same folder are faster
- Skips common Windows system folders such as `Windows`, `Program Files`, `$Recycle.Bin`, and `System Volume Information`
- `--limit` to cap how many results are printed
- `--exclude NAME` (repeatable) to skip folders by name, e.g. `node_modules`

## Usage

Requires Python 3.8 or newer on Windows. Paths with spaces need quotes in the command prompt.

Search for files with report in the name under your Documents folder:

```bat
python main.py C:\Users\yourname\Documents report
```

Only PDF files:

```bat
python main.py C:\Users\yourname\Documents report --ext .pdf
```

Search inside text files for a word. The file name keyword can be left out:

```bat
python main.py C:\Users\yourname\Documents --content budget
```

Combine both: files with notes in the name that also contain the word budget:

```bat
python main.py D:\projects notes --content budget
```

Content search prints the file path, line number, and the matching line:

```text
C:\Users\yourname\Documents\work\plan.txt:12: The budget for March is not final yet.
```

Files between 10 KB and 5 MB:

```bat
python main.py D:\projects notes --min-size 10KB --max-size 5MB
```

Skip folders you never want searched (repeat `--exclude` for each one):

```bat
python main.py D:\projects report --exclude node_modules --exclude dist
```

Rebuild the index cache (do this after adding or moving many files):

```bat
python main.py C:\Users\yourname\Documents report --rebuild-index
```

Each file name result is printed with its full path, size, and last modified time:

```text
C:\Users\yourname\Documents\work\quarterly-report.pdf  248.3 KB  2026-12-20 14:32:05
```

### Options

| Option | Description |
| --- | --- |
| `folder` | Folder to search (required) |
| `keyword` | Text to match in file names (optional when using `--content`) |
| `--content TEXT` | Search inside text files for TEXT |
| `--ext` | Only match this extension, e.g. `.pdf` |
| `--min-size` | Minimum file size, e.g. `1024`, `10KB`, `5MB` |
| `--max-size` | Maximum file size, e.g. `1024`, `10KB`, `5MB` |
| `--rebuild-index` | Ignore the cache and rescan the folder |
| `--limit` | Maximum number of results to print (default: 50) |
| `--exclude NAME` | Skip folders with this name; repeatable |

## How the cache works

On the first search, the tool walks the folder and saves a list of files (path, size, modified time) to `.win-quick-search-index.json` in the current directory. Later searches of the same folder read that file instead of walking the disk again. If you search a different folder, or change the `--exclude` list, the cache is rebuilt. Entries for files that no longer exist are dropped when the cache is loaded. File contents are read fresh on every `--content` search; only the file list is cached.

## Limitations

- The cache can go stale. New or moved files will not show up until you run with `--rebuild-index`.
- Content search only reads known text extensions (txt, md, py, json, csv, log, etc.), skips files larger than 5 MB, and skips binary files. It does not search inside Word, PDF, or zip files.
- It does not follow symbolic links, to avoid loops.
- Folders you do not have permission to read are skipped.
- Very large folders still take a while on the first scan.

## Roadmap

Planned work is listed in [ROADMAP.md](ROADMAP.md).

## License

MIT. See the [LICENSE](LICENSE) file.
