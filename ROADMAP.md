# Roadmap

This is a rough plan, in the order I expect to work on things. No dates are promised; each version is done when the checks under it pass on my own machine.

## v0.1 - Command-line search with cache (current)

Problem: finding a file in a big folder tree by clicking through Explorer is slow. Sometimes I do not remember the file name at all, only a word inside the file.

- [x] Recursive search by file name keyword using `os.scandir`
- [x] Full-text content search with `--content` in text files (txt, md, py, json, csv, log, etc.), skipping binary files and files over 5 MB, printing path, line number, and matching line
- [x] `--ext`, `--min-size`, `--max-size`, and `--limit` filters
- [x] JSON index cache (`.win-quick-search-index.json`) with `--rebuild-index`
- [x] Skip common Windows system folders
- [x] Print path, size, and modified time for each file name match

How I check it: create a test folder with nested subfolders and files of known names, sizes, and contents. Run name searches with each filter and confirm the printed matches are exactly the files I expect. Run a `--content` search for a word that appears on known lines and confirm the paths and line numbers are right, and that a binary file and a file over 5 MB are skipped. Run the same search twice and confirm the second run reports using the cache.

## v0.2 - Incremental index and exclude settings

Problem: the cache goes stale as soon as files change, and the only fix today is a full rescan. Some folders (build output, `node_modules`, game installs) also waste scan time and I cannot exclude my own choices. Content search also re-reads every text file each time.

- [ ] Compare folder modified times against the cache and only rescan folders that changed
- [x] Drop cache entries for files that no longer exist
- [x] `--exclude` option to skip folders by name, repeatable
- [ ] Optional config file so excludes do not have to be typed every time
- [ ] Only re-read files for content search when their modified time changed since the last content search

How I check it: index a test folder, then add one file, delete one file, and rename one file. The next search should find the new name, not the deleted one, without `--rebuild-index`. A search with `--exclude` should return no results from the excluded folder.

## v0.3 - Pinyin initials and fuzzy matching

Problem: many of my files have Chinese names. Typing the full name is slow, and I often only remember roughly how a name was spelled.

- [ ] Match Chinese file names by pinyin first letters
- [ ] Fuzzy matching so small typos or missing letters still find the file
- [ ] Rank exact matches above fuzzy matches

How I check it: make test files with Chinese names and with names that differ by one letter. Searching by pinyin initials and by a slightly misspelled keyword should list the right files, with exact matches first.

## v0.4 - Simple GUI and right-click menu

Problem: the command line is fine for me, but opening a terminal and typing a full folder path every time is still friction.

- [ ] Small window (standard library `tkinter`) with a folder picker, keyword box, content search box, and results list
- [ ] Double-click a result to open its folder in Explorer
- [ ] Optional Explorer right-click entry: "Search in this folder"

How I check it: pick a folder in the GUI, run a name search and a content search, and confirm the results match what the command line prints for the same folder and keywords. Use the right-click entry on a folder and confirm the GUI opens with that folder already filled in.

## Later - Packaged .exe

Problem: using the tool on another Windows PC currently means installing Python first.

- [ ] Build a single-file `.exe` (for example with PyInstaller) and attach it to a GitHub release
- [ ] Keep the Python script as the source of truth; the exe is just packaging

How I check it: download the exe on a Windows machine without Python installed, run a name search and a content search against a known folder, and confirm the results match the script version.
