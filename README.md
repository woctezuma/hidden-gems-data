# Hidden Gems: Data

This folder contains review data required to compute [regional rankings of hidden gems](https://github.com/woctezuma/hidden-gems).

## Data Files

| File | Description |
|------|-------------|
| `idlist.txt` | List of 1,000 Steam app IDs |
| `list_all_languages.txt` | All 24 supported language codes |
| `dict_review_languages.txt` | Per-app, per-language vote counts (`voted`, `voted_up`, `voted_down`) |
| `previously_detected_languages.txt` | Per-app review-to-language mappings for 1,247 apps |

## Overview

| Metric | Value |
|--------|-------|
| Apps tracked | 1,007 |
| Total votes | 948,314 |
| Overall positive rate | **94.3%** |
| Languages supported | 24 |

## Language Breakdown

English dominates with **538K votes (57%)**, followed by Chinese (138K, 15%) and Russian (63K, 7%). Smaller languages like Greek (152 votes) and Swedish (706) have minimal coverage.

| Tier | Languages | Characteristics |
|------|-----------|-----------------|
| Major | `en`, `zh-cn`, `ru`, `ko` | 43K–538K votes each |
| Mid | `es`, `de`, `pt`, `fr`, `ja`, `pl`, `it`, `tr` | 8K–30K votes |
| Minor | `th`, `no`, `cs`, `nl`, `da`, `hu`, `ro`, `fi`, `bg`, `uk`, `sv`, `el` | <4K votes each |

### Per-Language Statistics

| Language | Apps | Total Votes | Up% | Avg/App |
|----------|------|-------------|-----|---------|
| en | 998 | 538,177 | 94.0% | 539.3 |
| zh-cn | 960 | 137,846 | 94.5% | 143.6 |
| ru | 965 | 63,238 | 94.3% | 65.5 |
| ko | 870 | 43,694 | 93.9% | 50.2 |
| es | 922 | 29,847 | 96.3% | 32.4 |
| de | 933 | 28,402 | 94.5% | 30.4 |
| pt | 894 | 24,039 | 96.0% | 26.9 |
| fr | 939 | 22,716 | 94.2% | 24.2 |
| ja | 849 | 12,916 | 93.9% | 15.2 |
| pl | 782 | 9,941 | 96.0% | 12.7 |
| it | 781 | 9,162 | 94.9% | 11.7 |
| tr | 665 | 8,845 | 94.3% | 13.3 |
| th | 550 | 3,404 | **97.2%** | 6.2 |
| no | 307 | 2,978 | 96.5% | 9.7 |
| cs | 611 | 2,674 | 96.1% | 4.4 |
| nl | 522 | 2,128 | 95.0% | 4.1 |
| da | 360 | 1,658 | 95.4% | 4.6 |
| hu | 451 | 1,629 | 95.8% | 3.6 |
| ro | 276 | 1,509 | **97.9%** | 5.5 |
| fi | 468 | 967 | 95.4% | 2.1 |
| bg | 197 | 915 | 94.6% | 4.6 |
| uk | 283 | 771 | 94.0% | 2.7 |
| sv | 481 | 706 | 94.1% | 1.5 |
| el | 211 | 152 | 96.7% | 0.7 |

Notable: **Thai (97.2%)** and **Romanian (97.9%)** have the highest positive ratios despite low volume.

## Hidden Gems

**220 apps** qualify as hidden gems (50–500 English reviews, 95%+ positive). Top examples:

| App ID | EN Votes | Up | Down | Ratio |
|--------|----------|----|------|-------|
| 516480 | 93 | 93 | 0 | 100.0% |
| 305760 | 101 | 101 | 0 | 100.0% |
| 716650 | 99 | 99 | 0 | 100.0% |
| 439490 | 127 | 127 | 0 | 100.0% |
| 603960 | 273 | 272 | 1 | 99.6% |
| 624460 | 148 | 147 | 1 | 99.3% |
| 748490 | 247 | 245 | 2 | 99.2% |

## Regional Gems (Non-English Dominant)

**54 apps** have 2x+ more votes in a non-English language than English, led by Chinese:

| App ID | Language | Lang Votes | EN Votes | Ratio |
|--------|----------|------------|----------|-------|
| 588040 | zh-cn | 2,299 | 42 | 55x |
| 720280 | zh-cn | 1,280 | 189 | 7x |
| 370280 | zh-cn | 1,099 | 94 | 12x |
| 593200 | zh-cn | 1,062 | 22 | 48x |
| 705120 | zh-cn | 978 | 142 | 7x |
| 552280 | zh-cn | 881 | 21 | 42x |
| 740260 | zh-cn | 785 | 17 | 46x |
| 473460 | zh-cn | 504 | 2 | 252x |

## Most Reviewed Apps

| App ID | Total Votes | Up% | Languages | EN Votes |
|--------|-------------|-----|-----------|----------|
| 35140 | 16,396 | 96.2% | 24 | 7,935 |
| 406150 | 9,925 | 95.2% | 24 | 4,924 |
| 351640 | 8,786 | 97.9% | 24 | 4,340 |
| 447530 | 7,154 | 97.6% | 18 | 3,734 |
| 405640 | 7,064 | 96.0% | 24 | 4,460 |
| 420110 | 6,937 | 97.4% | 22 | 1,597 |
| 253230 | 5,771 | 98.5% | 21 | 4,914 |

## Best-Rated Apps (min 1,000 votes)

| App ID | Total Votes | Up% | Languages |
|--------|-------------|-----|-----------|
| 745880 | 3,315 | 98.9% | 19 |
| 411960 | 1,455 | 98.7% | 18 |
| 552280 | 1,045 | 98.7% | 4 |
| 344770 | 1,474 | 98.6% | 15 |
| 253230 | 5,771 | 98.5% | 21 |
| 337340 | 3,885 | 98.3% | 20 |
| 420530 | 5,811 | 98.1% | 19 |

## Language Co-occurrence

Most common language pairs (apps reviewed in both):

| Pair | Apps |
|------|------|
| en + ru | 965 |
| en + zh-cn | 959 |
| en + fr | 939 |
| de + en | 933 |
| ru + zh-cn | 931 |

English reviews almost always coexist with Russian and Chinese.

## Outliers

- **App 616090**: **64.5% downvote rate** (818 of 1,269 votes) — dramatically worse than any other app in the dataset.
- **App 473460**: Only 2 English votes but 504 Chinese votes (252x ratio) — almost invisible in Western markets.

## Vote Distribution

| Stat | Value |
|------|-------|
| Median votes per app | 489 |
| Mean votes per app | 942 |
| Max votes | 16,396 |
| Min votes | 0 |
| Apps with 20+ languages | 234 |
| Apps with <5 languages | 30 |

## Top Hidden Gems per Language

Scored by `positive_ratio × log(total_votes)` (min 100 votes):

| Language | Top App | Votes | Up% | Score |
|----------|---------|-------|-----|-------|
| en | 35140 | 7,935 | 95.3% | 8.56 |
| zh-cn | 420110 | 3,454 | 97.6% | 7.95 |
| ru | 214730 | 2,024 | 97.2% | 7.40 |
| ko | 644560 | 1,159 | 96.8% | 6.83 |
| es | 35140 | 1,382 | 97.9% | 7.08 |
| de | 493900 | 680 | 96.8% | 6.31 |
| ja | 400910 | 462 | 99.1% | 6.08 |
| fr | 35140 | 518 | 95.9% | 6.00 |
