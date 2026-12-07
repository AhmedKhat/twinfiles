# twinfiles

Find duplicate files by content. Point it at one or more folders and it shows which files are exact copies and how much space you would get back.

- **Scan-only by default.** It only reads files. The optional `--move-to` flag moves extra copies into a folder you choose. It never deletes anything.
- **Fast.** Files are compared by size first, then by the first 64 KiB, and only then by a full SHA-256. Big unique files are rarely read in full.
- **No dependencies.** Python 3.8+ standard library only. Works on Windows, macOS and Linux.
- Skips symlinks, and does not count hard links to the same file as duplicates.

## Install

```
pip install .
```

Or run without installing: `python -m twinfiles <folder>`

## Usage

```
twinfiles ~/Downloads ~/Documents
twinfiles D:\Photos --min-size 1048576 --exclude .git --exclude "*.tmp"
twinfiles ~/Downloads --json > dupes.json
twinfiles ~/Downloads --move-to ~/Downloads/_dupes
```

Example output:

```
[1] 4.2 MB x 3
    /home/me/Downloads/report.pdf
    /home/me/Downloads/report (1).pdf
    /home/me/Documents/report.pdf
1 duplicate group(s), 8.4 MB reclaimable
```

Options:

| Option | Meaning |
| --- | --- |
| `--min-size BYTES` | Ignore smaller files (default 1, so empty files are ignored) |
| `--exclude PATTERN` | Skip files or folders matching the pattern. Repeatable |
| `--json` | Machine-readable output |
| `--move-to DIR` | Keep the first path of each group, move the others into DIR. Name clashes get a number suffix |

Within a group, paths are sorted alphabetically and the first one is kept by `--move-to`. Check the list before using it.

## Tests

```
python -m unittest discover -s tests
```

## License

MIT. See [LICENSE](LICENSE).
