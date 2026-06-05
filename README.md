# csvtidy

A small command line tool that cleans messy CSV files so you stop fixing them by hand.

You know the file. Headers like `First Name `, random trailing spaces in every cell, a few duplicate rows, an empty column someone forgot to delete, and a BOM that Excel sneaks in. `csvtidy` takes that and gives you back something predictable.

## What it does

- Rewrites headers to snake_case (`First Name ` becomes `first_name`)
- Trims whitespace from every cell
- Drops rows that are completely empty
- Drops exact duplicate rows
- Drops columns that are empty in every row
- Tells you exactly what it changed

Every step can be turned off with a flag if you want to keep something.

## Install

```bash
pip install csvtidy
```

Or run it straight from the source checkout:

```bash
git clone https://github.com/Definisi/csvtidy
cd csvtidy
pip install -e .
```

## Use it

```bash
# print the cleaned file to the screen
csvtidy messy.csv

# write it somewhere
csvtidy messy.csv -o clean.csv

# keep duplicates, drop everything else
csvtidy messy.csv --keep-duplicates -o clean.csv
```

Try it on the bundled example:

```bash
csvtidy examples/messy_sample.csv
```

Output:

```
first_name,e_mail
Ada,ada@x.com
Grace,grace@x.com
csvtidy: 4 rows in, 2 out (1 dupes, 1 empty rows, 1 empty cols removed)
```

The report line goes to stderr, so piping the cleaned CSV stays clean.

## Use it as a library

The cleaning logic has no file IO, so you can call it on rows you already have:

```python
from csvtidy import tidy_rows

rows = [{"Name ": "  Ada  ", "City": " Jakarta "}]
cleaned, report = tidy_rows(rows)
print(cleaned)          # [{'name': 'Ada', 'city': 'Jakarta'}]
print(report.summary()) # 1 rows in, 1 out (0 dupes, 0 empty rows, 0 empty cols removed)
```

## Why it is built this way

The interesting logic lives in `core.py` and never touches the disk. That keeps it easy to test, which is the whole point. The CLI in `cli.py` is a thin wrapper that reads a file, calls `tidy_rows`, and writes the result. If you want different IO (a database, an API, a stream) you reuse the core and write your own wrapper.

## Develop

```bash
pip install -e .
pytest
```

## License

MIT. See [LICENSE](LICENSE).
