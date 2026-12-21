# Hidden Gems: Data

This folder contains review data required to compute [regional rankings of hidden gems](https://github.com/woctezuma/hidden-gems).

## Data Files

| File | Description |
|------|-------------|
| `idlist.txt` | List of 1,000 Steam app IDs (source) |
| `list_all_languages.txt` | All 24 supported language codes (source) |
| `dict_review_languages.txt` | Per-app, per-language vote counts (`voted`, `voted_up`, `voted_down`), as a Python dict literal (source) |
| `previously_detected_languages.txt` | Per-app review-to-language mappings for 1,246 apps, as a Python dict literal (source) |
| `data/review_languages.csv` | Vote counts as CSV: `app_id,language,voted,voted_up,voted_down` (generated locally, not committed) |
| `data/detected_languages.csv.gz` | Review-to-language mappings as gzipped CSV: `app_id,review_id,language` (generated locally, not committed) |
| `scripts/build_data.py` | Converts, validates, and recomputes all statistics (standard library only) |

The source `.txt` files are single-line Python dict literals with single quotes, so standard
data tools (pandas, jq, spreadsheets) cannot read them directly. Run
`python3 scripts/build_data.py convert` to generate CSV versions under `data/`. These files
are git-ignored and not committed; regenerate them locally after cloning.

Note: `previously_detected_languages.txt` also contains a top-level `has_changed: True`
metadata flag. It is not an app and is excluded from `data/detected_languages.csv.gz`.

## Usage

Generate the CSVs first (they are not committed):

```bash
python3 scripts/build_data.py convert
```

```python
import pandas as pd

votes = pd.read_csv("data/review_languages.csv")
detected = pd.read_csv("data/detected_languages.csv.gz")  # gzip is handled automatically
```

Standard-library alternative:

```python
import csv
import gzip

with gzip.open("data/detected_languages.csv.gz", "rt") as f:
    for row in csv.DictReader(f):
        print(row["app_id"], row["review_id"], row["language"])
```

## Overview

`dict_review_languages.txt` covers **1,007 apps**: the 1,000 IDs from `idlist.txt` plus 7
additional apps (`233980`, `320090`, `329970`, `363980`, `402040`, `534290`, `561740`).
`previously_detected_languages.txt` covers **1,246 apps** and 1,013,687 review-to-language
mappings (not 1,247 apps: the 1,247th top-level key is the `has_changed` metadata flag).

<!-- BEGIN GENERATED:overview -->
| Metric | Value |
|--------|-------|
| Apps in `dict_review_languages.txt` | 1,007 |
| Total votes | 948,314 |
| Overall positive rate | **94.3%** |
| Languages supported | 24 |
| Apps in `previously_detected_languages.txt` | 1,246 |
| Detected review-to-language mappings | 1,013,687 |
| Distinct detected language codes | 49 |
<!-- END GENERATED:overview -->

## Language Breakdown

English dominates with **538K votes (57%)**, followed by Chinese (138K, 15%) and Russian (63K, 7%). Smaller languages like Greek (152 votes) and Swedish (706) have minimal coverage.

| Tier | Languages | Characteristics |
|------|-----------|-----------------|
| Major | `en`, `zh-cn`, `ru`, `ko` | 43K–538K votes each |
| Mid | `es`, `de`, `pt`, `fr`, `ja`, `pl`, `it`, `tr` | 8K–30K votes |
| Minor | `th`, `no`, `cs`, `nl`, `da`, `hu`, `ro`, `fi`, `bg`, `uk`, `sv`, `el` | <4K votes each |

In the per-language table below, **Apps** counts apps with at least one vote in that language
(1,083 zero-vote entries in the source file are excluded).

<!-- BEGIN GENERATED:languages -->
| Language | Apps (>=1 vote) | Total Votes | Up% | Avg/App |
|----------|-----------------|-------------|-----|---------|
| en | 998 | 538,177 | 94.0% | 539.3 |
| zh-cn | 944 | 137,846 | 94.5% | 146.0 |
| ru | 961 | 63,238 | 94.3% | 65.8 |
| ko | 863 | 43,694 | 93.9% | 50.6 |
| es | 913 | 29,847 | 96.3% | 32.7 |
| de | 921 | 28,402 | 94.5% | 30.8 |
| pt | 876 | 24,039 | 96.0% | 27.4 |
| fr | 930 | 22,716 | 94.2% | 24.4 |
| ja | 844 | 12,916 | 93.9% | 15.3 |
| pl | 753 | 9,941 | 96.0% | 13.2 |
| it | 766 | 9,162 | 94.9% | 12.0 |
| tr | 649 | 8,845 | 94.3% | 13.6 |
| th | 511 | 3,404 | 97.2% | 6.7 |
| no | 268 | 2,978 | 96.5% | 11.1 |
| cs | 506 | 2,674 | 96.1% | 5.3 |
| nl | 422 | 2,128 | 95.0% | 5.0 |
| da | 310 | 1,658 | 95.4% | 5.3 |
| hu | 418 | 1,629 | 95.8% | 3.9 |
| ro | 229 | 1,509 | 97.9% | 6.6 |
| fi | 340 | 967 | 95.4% | 2.8 |
| bg | 140 | 915 | 94.6% | 6.5 |
| uk | 235 | 771 | 94.0% | 3.3 |
| sv | 287 | 706 | 94.1% | 2.5 |
| el | 108 | 152 | 96.7% | 1.4 |
<!-- END GENERATED:languages -->

Notable: **Thai (97.2%)** and **Romanian (97.9%)** have the highest positive ratios despite low volume.

## Detected Language Coverage

`list_all_languages.txt` defines 24 supported language codes, and `dict_review_languages.txt`
only uses those 24. However, `previously_detected_languages.txt` contains **49 distinct
language codes**: the 24 supported ones plus 25 others, including `unknown` (8,038 mappings).
Analyses that join the two files should filter or map the extra codes explicitly.

<!-- BEGIN GENERATED:detected-coverage -->
| Metric | Value |
|--------|-------|
| Supported language codes (`list_all_languages.txt`) | 24 |
| Distinct codes in `previously_detected_languages.txt` | 49 |
| Detected codes outside the supported list | 25 |
| Mappings tagged `unknown` | 8,038 |

Codes outside the supported list: af, ar, ca, cy, et, fa, he, hr, id, kn, lt, lv, mk, pa, sk, sl, so, sq, sw, ta, tl, unknown, ur, vi, zh-tw.
<!-- END GENERATED:detected-coverage -->

## Hidden Gems

<!-- BEGIN GENERATED:hidden-gems -->
**220 apps** qualify as hidden gems (50-500 English reviews, 95%+ positive). Top examples:

| App ID | EN Votes | Up | Down | Ratio |
|--------|----------|----|------|-------|
| 439490 | 127 | 127 | 0 | 100.0% |
| 691450 | 108 | 108 | 0 | 100.0% |
| 305760 | 101 | 101 | 0 | 100.0% |
| 716650 | 99 | 99 | 0 | 100.0% |
| 516480 | 93 | 93 | 0 | 100.0% |
| 490220 | 88 | 88 | 0 | 100.0% |
| 398000 | 85 | 85 | 0 | 100.0% |
<!-- END GENERATED:hidden-gems -->

## Regional Gems (Non-English Dominant)

<!-- BEGIN GENERATED:regional-gems -->
**75 apps** have 2x+ more votes in a non-English language than in English (apps with zero English votes excluded). Top examples:

| App ID | Language | Lang Votes | EN Votes | Ratio |
|--------|----------|------------|----------|-------|
| 473460 | zh-cn | 504 | 2 | 252x |
| 765640 | zh-cn | 134 | 1 | 134x |
| 713260 | zh-cn | 96 | 1 | 96x |
| 543930 | zh-cn | 188 | 2 | 94x |
| 570980 | zh-cn | 288 | 4 | 72x |
| 630060 | zh-cn | 227 | 4 | 57x |
| 588040 | zh-cn | 2,299 | 42 | 55x |
| 593200 | zh-cn | 1,062 | 22 | 48x |
<!-- END GENERATED:regional-gems -->

## Most Reviewed Apps

<!-- BEGIN GENERATED:most-reviewed -->
| App ID | Total Votes | Up% | Languages | EN Votes |
|--------|-------------|-----|-----------|----------|
| 35140 | 16,396 | 96.2% | 24 | 7,935 |
| 406150 | 9,925 | 95.2% | 23 | 4,924 |
| 351640 | 8,786 | 97.9% | 23 | 4,340 |
| 447530 | 7,154 | 97.6% | 18 | 3,734 |
| 405640 | 7,064 | 96.0% | 23 | 4,460 |
| 420110 | 6,937 | 97.4% | 22 | 1,597 |
| 495890 | 6,780 | 95.2% | 23 | 2,218 |
<!-- END GENERATED:most-reviewed -->

## Best-Rated Apps (min 1,000 votes)

<!-- BEGIN GENERATED:best-rated -->
| App ID | Total Votes | Up% | Languages |
|--------|-------------|-----|-----------|
| 745880 | 3,315 | 98.9% | 19 |
| 411960 | 1,455 | 98.7% | 18 |
| 552280 | 1,045 | 98.7% | 4 |
| 344770 | 1,474 | 98.6% | 15 |
| 253230 | 5,771 | 98.5% | 21 |
| 337340 | 3,885 | 98.3% | 20 |
| 597220 | 1,906 | 98.2% | 20 |
<!-- END GENERATED:best-rated -->

## Language Co-occurrence

<!-- BEGIN GENERATED:co-occurrence -->
Most common language pairs (apps with at least one vote in both):

| Pair | Apps |
|------|------|
| en + ru | 961 |
| en + zh-cn | 943 |
| en + fr | 930 |
| de + en | 921 |
| fr + ru | 919 |
<!-- END GENERATED:co-occurrence -->

## Outliers

- **App 616090**: **64.5% downvote rate** (818 of 1,269 votes) — dramatically worse than any other app in the dataset.
- **App 473460**: Only 2 English votes but 504 Chinese votes (252x ratio) — almost invisible in Western markets.

## Vote Distribution

<!-- BEGIN GENERATED:distribution -->
| Stat | Value |
|------|-------|
| Median votes per app | 489 |
| Mean votes per app | 941.7 |
| Max votes | 16,396 |
| Min votes | 0 |
| Apps with 20+ languages (>=1 vote) | 163 |
| Apps with <5 languages (>=1 vote) | 37 |
<!-- END GENERATED:distribution -->

## Top Hidden Gems per Language

<!-- BEGIN GENERATED:top-per-language -->
Scored by `positive_ratio * ln(total_votes)` (min 100 votes), for the 8 most-reviewed languages:

| Language | Top App | Votes | Up% | Score |
|----------|---------|-------|-----|-------|
| en | 35140 | 7,935 | 95.3% | 8.56 |
| zh-cn | 420110 | 3,454 | 97.6% | 7.95 |
| ru | 214730 | 2,024 | 97.2% | 7.40 |
| ko | 644560 | 1,159 | 96.8% | 6.83 |
| es | 35140 | 1,382 | 97.9% | 7.08 |
| de | 493900 | 680 | 96.8% | 6.31 |
| pt | 35140 | 1,220 | 98.3% | 6.98 |
| fr | 35140 | 518 | 95.9% | 6.00 |
<!-- END GENERATED:top-per-language -->

## Validating and Regenerating

All commands use only the Python standard library:

```bash
python3 scripts/build_data.py convert        # regenerate data/*.csv* from the source .txt files
python3 scripts/build_data.py validate       # consistency checks (exit 1 on error)
python3 scripts/build_data.py stats          # print every table above as Markdown
python3 scripts/build_data.py readme         # refresh the generated README sections
python3 scripts/build_data.py readme --check # fail if the generated README sections are stale
```

Sections between `<!-- BEGIN GENERATED:... -->` and `<!-- END GENERATED:... -->` markers are
auto-generated by `scripts/build_data.py readme`; do not edit them by hand. `validate` checks
that every `idlist.txt` ID has vote data, that `voted == voted_up + voted_down` everywhere, and
that no unsupported language keys or negative counts appear. It also warns about the 7 apps
missing from `idlist.txt` and the 25 detected codes outside the supported list.
