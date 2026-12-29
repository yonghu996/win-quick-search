# Changelog

## Unreleased

- `--exclude NAME` option (repeatable) to skip folders by name, e.g.
  `--exclude node_modules --exclude dist`. The exclude list is stored in
  the index cache; changing it triggers a rescan automatically.
- Cached index entries for files that no longer exist are dropped when
  the cache is loaded.
- Added `test_main.py` unit tests (`python -m unittest -v`).

## v0.1.0 - 2026-12-28

- Recursive file name search with `--ext`, `--min-size`, `--max-size`,
  and `--limit` filters.
- Full-text content search with `--content` in text files up to 5 MB.
- JSON index cache with `--rebuild-index`.
- Skips common Windows system folders.
