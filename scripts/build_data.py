#!/usr/bin/env python3
"""Convert, validate, and report on the hidden-gems source data.

Subcommands:
  convert   Convert the Python-literal .txt sources into CSV files under data/.
  validate  Run consistency checks on the source data (exit 1 on failure).
  stats     Print the README statistics as Markdown.
  readme    Refresh the generated sections of README.md (between markers).
  all       Run convert, validate, stats, and readme.

Only the Python standard library is used.
"""

import argparse
import ast
import csv
import gzip
import math
import re
import statistics
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
README = ROOT / "README.md"

HIDDEN_GEM_MIN_EN = 50
HIDDEN_GEM_MAX_EN = 500
HIDDEN_GEM_MIN_RATIO = 0.95
REGIONAL_GEM_MIN_RATIO = 2
TOP_N = 7
MIN_VOTES_BEST_RATED = 1000
MIN_VOTES_TOP_PER_LANGUAGE = 100


def load_sources():
    idlist = [
        line.strip()
        for line in (ROOT / "idlist.txt").read_text().splitlines()
        if line.strip()
    ]
    languages = ast.literal_eval((ROOT / "list_all_languages.txt").read_text())
    reviews = ast.literal_eval((ROOT / "dict_review_languages.txt").read_text())
    detected_raw = ast.literal_eval(
        (ROOT / "previously_detected_languages.txt").read_text()
    )
    detected = {k: v for k, v in detected_raw.items() if isinstance(v, dict)}
    meta = {k: v for k, v in detected_raw.items() if not isinstance(v, dict)}
    return idlist, languages, reviews, detected, meta


def cmd_convert(_args):
    _idlist, _languages, reviews, detected, meta = load_sources()
    DATA_DIR.mkdir(exist_ok=True)

    rows = []
    for app_id, langs in reviews.items():
        for lang, v in langs.items():
            rows.append((int(app_id), lang, v["voted"], v["voted_up"], v["voted_down"]))
    rows.sort()
    review_csv = DATA_DIR / "review_languages.csv"
    with review_csv.open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["app_id", "language", "voted", "voted_up", "voted_down"])
        writer.writerows(rows)

    detected_csv = DATA_DIR / "detected_languages.csv.gz"
    n_reviews = 0
    with gzip.open(detected_csv, "wt", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["app_id", "review_id", "language"])
        for app_id in sorted(detected, key=int):
            for review_id in sorted(detected[app_id], key=int):
                writer.writerow((app_id, review_id, detected[app_id][review_id]))
                n_reviews += 1

    print(f"Wrote {review_csv.relative_to(ROOT)} ({len(rows)} rows)")
    print(f"Wrote {detected_csv.relative_to(ROOT)} ({n_reviews} rows)")
    if meta:
        print(f"Source metadata kept out of the CSVs: {meta}")


def validate_sources():
    idlist, languages, reviews, detected, meta = load_sources()
    errors = []
    warnings = []

    missing = set(idlist) - set(reviews)
    if missing:
        errors.append(f"{len(missing)} idlist.txt IDs missing from dict_review_languages.txt")
    extra = set(reviews) - set(idlist)
    if extra:
        warnings.append(
            f"{len(extra)} apps in dict_review_languages.txt are not in idlist.txt: "
            + ", ".join(sorted(extra, key=int))
        )

    supported = set(languages)
    unknown_langs = {
        lang for langs in reviews.values() for lang in langs if lang not in supported
    }
    if unknown_langs:
        errors.append(f"Unsupported language keys in dict_review_languages.txt: {sorted(unknown_langs)}")

    for app_id, langs in reviews.items():
        for lang, v in langs.items():
            if v["voted"] != v["voted_up"] + v["voted_down"]:
                errors.append(f"App {app_id} ({lang}): voted != voted_up + voted_down")
            if min(v["voted"], v["voted_up"], v["voted_down"]) < 0:
                errors.append(f"App {app_id} ({lang}): negative vote count")

    expected_meta = {"has_changed"}
    if set(meta) - expected_meta:
        warnings.append(f"Unexpected metadata keys in previously_detected_languages.txt: {sorted(meta)}")

    detected_codes = {
        code for reviews_for_app in detected.values() for code in reviews_for_app.values()
    }
    extra_codes = sorted(detected_codes - supported)
    if extra_codes:
        warnings.append(
            f"{len(extra_codes)} detected language codes are outside the {len(supported)} "
            f"supported ones: {', '.join(extra_codes)}"
        )

    return errors, warnings, (idlist, languages, reviews, detected, meta)


def cmd_validate(_args):
    errors, warnings, _sources = validate_sources()
    for warning in warnings:
        print(f"WARNING: {warning}")
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        print(f"Validation failed with {len(errors)} error(s).", file=sys.stderr)
        return 1
    print("Validation passed (no errors).")
    return 0


def compute_stats():
    _idlist, languages, reviews, detected, meta = load_sources()
    supported = list(languages)

    per_lang_votes = Counter()
    per_lang_up = Counter()
    per_lang_apps = Counter()
    app_totals = {}
    app_lang_count = {}
    for app_id, langs in reviews.items():
        total = 0
        n_langs = 0
        for lang, v in langs.items():
            per_lang_votes[lang] += v["voted"]
            per_lang_up[lang] += v["voted_up"]
            total += v["voted"]
            if v["voted"] > 0:
                per_lang_apps[lang] += 1
                n_langs += 1
        app_totals[app_id] = total
        app_lang_count[app_id] = n_langs

    total_votes = sum(per_lang_votes.values())
    total_up = sum(per_lang_up.values())

    hidden_gems = []
    for app_id, langs in reviews.items():
        en = langs.get("en")
        if (
            en
            and HIDDEN_GEM_MIN_EN <= en["voted"] <= HIDDEN_GEM_MAX_EN
            and en["voted_up"] / en["voted"] >= HIDDEN_GEM_MIN_RATIO
        ):
            hidden_gems.append((app_id, en))
    hidden_gems.sort(key=lambda item: (-item[1]["voted_up"] / item[1]["voted"], -item[1]["voted"]))

    regional_gems = []
    for app_id, langs in reviews.items():
        en_votes = langs.get("en", {}).get("voted", 0)
        if en_votes == 0:
            continue
        for lang, v in langs.items():
            if lang != "en" and v["voted"] >= REGIONAL_GEM_MIN_RATIO * en_votes:
                regional_gems.append((app_id, lang, v["voted"], en_votes))
                break
    regional_gems.sort(key=lambda item: (-item[2] / item[3], -item[2]))

    most_reviewed = sorted(reviews, key=lambda a: -app_totals[a])[:TOP_N]

    best_rated = sorted(
        (a for a in reviews if app_totals[a] >= MIN_VOTES_BEST_RATED),
        key=lambda a: -sum(v["voted_up"] for v in reviews[a].values()) / app_totals[a],
    )[:TOP_N]

    pair_counts = Counter()
    for langs in reviews.values():
        present = sorted(lang for lang, v in langs.items() if v["voted"] > 0)
        for i, first in enumerate(present):
            for second in present[i + 1 :]:
                pair_counts[(first, second)] += 1

    top_per_language = []
    for lang in sorted(supported, key=lambda l: -per_lang_votes[l])[:8]:
        candidates = [
            (app_id, v)
            for app_id, langs in reviews.items()
            for l, v in langs.items()
            if l == lang and v["voted"] >= MIN_VOTES_TOP_PER_LANGUAGE
        ]
        if not candidates:
            continue
        app_id, v = max(
            candidates, key=lambda item: (item[1]["voted_up"] / item[1]["voted"]) * math.log(item[1]["voted"])
        )
        score = (v["voted_up"] / v["voted"]) * math.log(v["voted"])
        top_per_language.append((lang, app_id, v["voted"], v["voted_up"] / v["voted"], score))

    detected_codes = Counter(
        code for reviews_for_app in detected.values() for code in reviews_for_app.values()
    )
    n_detected_reviews = sum(detected_codes.values())

    return {
        "languages": supported,
        "per_lang_votes": per_lang_votes,
        "per_lang_up": per_lang_up,
        "per_lang_apps": per_lang_apps,
        "app_totals": app_totals,
        "app_lang_count": app_lang_count,
        "total_votes": total_votes,
        "total_up": total_up,
        "hidden_gems": hidden_gems,
        "regional_gems": regional_gems,
        "most_reviewed": most_reviewed,
        "best_rated": best_rated,
        "pair_counts": pair_counts,
        "top_per_language": top_per_language,
        "detected": detected,
        "detected_codes": detected_codes,
        "n_detected_reviews": n_detected_reviews,
        "meta": meta,
        "reviews": reviews,
    }


def pct(up, voted):
    return f"{100 * up / voted:.1f}%" if voted else "n/a"


def build_sections(stats):
    reviews = stats["reviews"]
    app_totals = stats["app_totals"]
    per_lang_votes = stats["per_lang_votes"]
    per_lang_up = stats["per_lang_up"]
    per_lang_apps = stats["per_lang_apps"]
    sections = {}

    lines = [
        "| Metric | Value |",
        "|--------|-------|",
        f"| Apps in `dict_review_languages.txt` | {len(reviews):,} |",
        f"| Total votes | {stats['total_votes']:,} |",
        f"| Overall positive rate | **{pct(stats['total_up'], stats['total_votes'])}** |",
        f"| Languages supported | {len(stats['languages'])} |",
        f"| Apps in `previously_detected_languages.txt` | {len(stats['detected']):,} |",
        f"| Detected review-to-language mappings | {stats['n_detected_reviews']:,} |",
        f"| Distinct detected language codes | {len(stats['detected_codes'])} |",
    ]
    sections["overview"] = "\n".join(lines)

    lines = [
        "| Language | Apps (>=1 vote) | Total Votes | Up% | Avg/App |",
        "|----------|-----------------|-------------|-----|---------|",
    ]
    for lang in sorted(stats["languages"], key=lambda l: -per_lang_votes[l]):
        votes = per_lang_votes[lang]
        apps = per_lang_apps[lang]
        avg = f"{votes / apps:.1f}" if apps else "0.0"
        lines.append(f"| {lang} | {apps} | {votes:,} | {pct(per_lang_up[lang], votes)} | {avg} |")
    sections["languages"] = "\n".join(lines)

    lines = [
        f"**{len(stats['hidden_gems'])} apps** qualify as hidden gems "
        f"({HIDDEN_GEM_MIN_EN}-{HIDDEN_GEM_MAX_EN} English reviews, "
        f"{HIDDEN_GEM_MIN_RATIO:.0%}+ positive). Top examples:",
        "",
        "| App ID | EN Votes | Up | Down | Ratio |",
        "|--------|----------|----|------|-------|",
    ]
    for app_id, en in stats["hidden_gems"][:TOP_N]:
        lines.append(
            f"| {app_id} | {en['voted']} | {en['voted_up']} | {en['voted_down']} "
            f"| {pct(en['voted_up'], en['voted'])} |"
        )
    sections["hidden-gems"] = "\n".join(lines)

    lines = [
        f"**{len(stats['regional_gems'])} apps** have {REGIONAL_GEM_MIN_RATIO}x+ more votes "
        "in a non-English language than in English (apps with zero English votes excluded). "
        "Top examples:",
        "",
        "| App ID | Language | Lang Votes | EN Votes | Ratio |",
        "|--------|----------|------------|----------|-------|",
    ]
    for app_id, lang, lang_votes, en_votes in stats["regional_gems"][:8]:
        lines.append(
            f"| {app_id} | {lang} | {lang_votes:,} | {en_votes:,} | {lang_votes / en_votes:.0f}x |"
        )
    sections["regional-gems"] = "\n".join(lines)

    lines = [
        "| App ID | Total Votes | Up% | Languages | EN Votes |",
        "|--------|-------------|-----|-----------|----------|",
    ]
    for app_id in stats["most_reviewed"]:
        langs = reviews[app_id]
        up = sum(v["voted_up"] for v in langs.values())
        lines.append(
            f"| {app_id} | {app_totals[app_id]:,} | {pct(up, app_totals[app_id])} "
            f"| {stats['app_lang_count'][app_id]} | {langs.get('en', {}).get('voted', 0):,} |"
        )
    sections["most-reviewed"] = "\n".join(lines)

    lines = [
        "| App ID | Total Votes | Up% | Languages |",
        "|--------|-------------|-----|-----------|",
    ]
    for app_id in stats["best_rated"]:
        up = sum(v["voted_up"] for v in reviews[app_id].values())
        lines.append(
            f"| {app_id} | {app_totals[app_id]:,} | {pct(up, app_totals[app_id])} "
            f"| {stats['app_lang_count'][app_id]} |"
        )
    sections["best-rated"] = "\n".join(lines)

    lines = [
        "Most common language pairs (apps with at least one vote in both):",
        "",
        "| Pair | Apps |",
        "|------|------|",
    ]
    for (first, second), count in stats["pair_counts"].most_common(5):
        lines.append(f"| {first} + {second} | {count} |")
    sections["co-occurrence"] = "\n".join(lines)

    totals = list(app_totals.values())
    lang_counts = list(stats["app_lang_count"].values())
    lines = [
        "| Stat | Value |",
        "|------|-------|",
        f"| Median votes per app | {statistics.median(totals):,.0f} |",
        f"| Mean votes per app | {statistics.mean(totals):,.1f} |",
        f"| Max votes | {max(totals):,} |",
        f"| Min votes | {min(totals):,} |",
        f"| Apps with 20+ languages (>=1 vote) | {sum(1 for n in lang_counts if n >= 20)} |",
        f"| Apps with <5 languages (>=1 vote) | {sum(1 for n in lang_counts if n < 5)} |",
    ]
    sections["distribution"] = "\n".join(lines)

    lines = [
        f"Scored by `positive_ratio * ln(total_votes)` (min {MIN_VOTES_TOP_PER_LANGUAGE} votes), "
        "for the 8 most-reviewed languages:",
        "",
        "| Language | Top App | Votes | Up% | Score |",
        "|----------|---------|-------|-----|-------|",
    ]
    for lang, app_id, votes, ratio, score in stats["top_per_language"]:
        lines.append(f"| {lang} | {app_id} | {votes:,} | {100 * ratio:.1f}% | {score:.2f} |")
    sections["top-per-language"] = "\n".join(lines)

    extra_codes = sorted(set(stats["detected_codes"]) - set(stats["languages"]))
    lines = [
        f"| Metric | Value |",
        f"|--------|-------|",
        f"| Supported language codes (`list_all_languages.txt`) | {len(stats['languages'])} |",
        f"| Distinct codes in `previously_detected_languages.txt` | {len(stats['detected_codes'])} |",
        f"| Detected codes outside the supported list | {len(extra_codes)} |",
        f"| Mappings tagged `unknown` | {stats['detected_codes'].get('unknown', 0):,} |",
        "",
        f"Codes outside the supported list: {', '.join(extra_codes)}.",
    ]
    sections["detected-coverage"] = "\n".join(lines)

    return sections


def cmd_stats(_args):
    stats = compute_stats()
    sections = build_sections(stats)
    for name, content in sections.items():
        print(f"<!-- {name} -->")
        print(content)
        print()
    return 0


MARKER_RE = re.compile(
    r"<!-- BEGIN GENERATED:(?P<name>[a-z-]+) -->\n.*?\n*<!-- END GENERATED:(?P=name) -->",
    re.DOTALL,
)


def render_readme(sections, text):
    def replace(match):
        name = match.group("name")
        if name not in sections:
            return match.group(0)
        return (
            f"<!-- BEGIN GENERATED:{name} -->\n"
            + sections[name]
            + f"\n<!-- END GENERATED:{name} -->"
        )

    return MARKER_RE.sub(replace, text)


def cmd_readme(args):
    sections = build_sections(compute_stats())
    text = README.read_text()
    updated = render_readme(sections, text)
    if args.check:
        if updated != text:
            print("README.md generated sections are stale. Run: python3 scripts/build_data.py readme")
            return 1
        print("README.md generated sections are up to date.")
        return 0
    README.write_text(updated)
    print("README.md generated sections refreshed.")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("convert", help="Convert source .txt files to CSV under data/")
    subparsers.add_parser("validate", help="Run consistency checks on the source data")
    subparsers.add_parser("stats", help="Print README statistics as Markdown")
    readme_parser = subparsers.add_parser("readme", help="Refresh generated README.md sections")
    readme_parser.add_argument("--check", action="store_true", help="Fail if README.md is stale")
    subparsers.add_parser("all", help="Run convert, validate, stats, and readme")
    args = parser.parse_args()

    if args.command == "convert":
        cmd_convert(args)
        return 0
    if args.command == "validate":
        return cmd_validate(args)
    if args.command == "stats":
        return cmd_stats(args)
    if args.command == "readme":
        return cmd_readme(args)
    if args.command == "all":
        cmd_convert(args)
        code = cmd_validate(args)
        if code:
            return code
        cmd_stats(args)
        return cmd_readme(args)
    return 0


if __name__ == "__main__":
    sys.exit(main())
