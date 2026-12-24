#!/usr/bin/env python3
"""Scheduled refresh: look at the official places for anything new.

1. The UAE open data portal (CC BY 4.0). If the dataset "Emirates Interbank Offered Rates" has a
   new file, or the known file changed, it is downloaded into sources/bayanat/ and the data is
   rebuilt. This is the only part a script does on its own.
2. The Emirates News Agency's monthly news sitemap. Announcements about the Base Rate that are
   not yet in data/base_rate.json are listed for a person to read and add.
3. The Central Bank of the UAE's EIBOR page. The site answers scripts with 403 and its terms limit
   reuse to personal, internal or non-commercial use, so this script only notes whether the page
   answered. It never pretends to be a browser. See SOURCES.md and incoming/README.md.

The day and the outcome go to data/last_check.json; a source that did not answer keeps its earlier date.

Prints a short report in Markdown (the workflow puts it in the job summary and in an issue).
Exit code 0 always; "changed=true" is written to $GITHUB_OUTPUT when files changed and
"attention=true" when a person should look.
"""
import hashlib
import html
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = "taza-open-data/1.0 (+https://github.com/taza-ae/uae-eibor)"
DATASET = "https://bayanat.ae/en/Datasets/Dataset-info?id=KtJDCeyeZfa_Gvt0Z-BgpHjS_vASl420uxkLEd48TGo"
DOWNLOAD = "https://bayanat.ae/api/DatasetResources/DownloadSingle?resourceID=%s&lang=en"
BANK_PAGE = "https://www.centralbank.ae/en/forex-eibor/eibor-rates/"
NEWS_SITEMAP = "https://www.wam.ae/sitemap/news/en/%04d/%02d/english.xml"
LAST_CHECK = os.path.join(ROOT, "data", "last_check.json")
MANIFEST = os.path.join(ROOT, "sources", "bayanat", "manifest.json")


def get(url, timeout=60):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, r.read()


def status_of(url):
    try:
        return get(url, 30)[0]
    except urllib.error.HTTPError as e:
        return e.code
    except Exception as e:  # network trouble is a result, not a failure of the job
        return "no answer (%s)" % type(e).__name__


def slug(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def record_check(results, today, path=LAST_CHECK):
    """Write what each source showed. `results` maps a source to its outcome, or to None when it did not answer."""
    doc = {"looked_on": today, "sources": {}}
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            doc["sources"] = json.load(f)["sources"]
    for name, result in results.items():
        if result is not None:
            doc["sources"][name] = {"answered_on": today, "result": result}
    with open(path, "w", encoding="utf-8") as f:
        json.dump(doc, f, indent=1, sort_keys=True)
        f.write("\n")
    return doc


def base_rate_news(known_urls, today=None):
    """Announcement links about the Base Rate in this month's and last month's news sitemaps."""
    y, m = (today or time.gmtime())[:2]
    months = [(y, m), (y - 1, 12) if m == 1 else (y, m - 1)]
    new, kept = [], []
    for yy, mm in months:
        _, body = get(NEWS_SITEMAP % (yy, mm))
        for loc in re.findall(r"<loc>([^<]+)</loc>", body.decode("utf-8", "replace")):
            slug_ = loc.rsplit("/", 1)[-1].lower()
            if "base-rate" not in slug_ and not ("interest-rate" in slug_ and ("uae" in slug_ or "cbuae" in slug_)):
                continue
            if loc in known_urls:
                continue
            (kept if "maintain" in slug_ else new).append(loc)
        time.sleep(2)
    return sorted(set(new)), sorted(set(kept))


def main():
    report, changed, attention = [], False, False
    seen = {"open_data_portal": None, "base_rate_announcements": None}
    with open(MANIFEST, encoding="utf-8") as f:
        manifest = json.load(f)
    known = {r["file_id"]: r for r in manifest["resources"]}

    try:
        _, page = get(DATASET)
        page = page.decode("utf-8", "replace")
        found = []
        for m in re.finditer(r"class=\"[^\"]*accordion-item[^\"]*\"\s+data-item='(\{.*?\})'", page):
            item = json.loads(html.unescape(m.group(1)))
            found.append({"token": item["ID"], "file_id": item["FileID"], "name": item["NameEN"]})
        if not found:
            attention = True
            report.append("- Open data portal: the dataset page no longer lists its files in the form this script reads. Look at it by hand: %s" % DATASET)
        for res in found:
            time.sleep(10)  # the portal's robots.txt asks for ten seconds between requests
            _, body = get(DOWNLOAD % res["token"])  # the token is new on every visit
            digest = hashlib.sha256(body).hexdigest()
            old = known.get(res["file_id"])
            if old and old["sha256"] == digest:
                report.append("- Open data portal: `%s` unchanged." % res["name"])
                continue
            if not body.startswith(b"PK"):
                report.append("- Open data portal: `%s` did not come back as a workbook; left alone." % res["name"])
                continue
            fname = old["file"] if old else slug(res["name"]) + ".xlsx"
            with open(os.path.join(ROOT, "sources", "bayanat", fname), "wb") as f:
                f.write(body)
            entry = {"file_id": res["file_id"], "name": res["name"], "file": fname, "sha256": digest,
                     "bytes": len(body), "fetched": time.strftime("%Y-%m-%d")}
            known[res["file_id"]] = entry
            changed = True
            report.append("- Open data portal: **%s** `%s` (%d bytes). %s" % (
                "changed file" if old else "new file", res["name"], len(body),
                "Rebuilt." if old else "A person must add it to tools/build.py and check its licence line."))
            attention = attention or not old
        if found:
            seen["open_data_portal"] = "a new or changed file" if changed else "no new file"
    except Exception as e:
        report.append("- Open data portal: could not be read (%s: %s). Nothing changed." % (type(e).__name__, e))

    if changed:
        manifest["resources"] = sorted(known.values(), key=lambda r: r["file"])
        with open(MANIFEST, "w", encoding="utf-8") as f:
            json.dump(manifest, f, indent=1)
            f.write("\n")
        subprocess.run([sys.executable, os.path.join(ROOT, "tools", "build.py")], check=True)

    try:
        with open(os.path.join(ROOT, "data", "base_rate.json"), encoding="utf-8") as f:
            base = json.load(f)["changes"]
        new, kept = base_rate_news({b["source_url"] for b in base})
        for loc in new:
            attention = True
            report.append("- Base Rate: an announcement that is not in `data/base_rate.json` yet: %s . Read it and add a record if the rate changed." % loc)
        for loc in kept:
            report.append("- Base Rate: kept unchanged, no record needed: %s" % loc)
        if not new:
            report.append("- Base Rate: no new change announced; the table ends on %s at %.2f%%." % (base[-1]["effective_date"], base[-1]["rate_pct"]))
        seen["base_rate_announcements"] = "an announcement to read" if new else "no new change"
    except Exception as e:
        report.append("- Base Rate: the news sitemap could not be read (%s: %s)." % (type(e).__name__, e))

    code = status_of(BANK_PAGE)
    if code == 200:
        report.append("- Central Bank's EIBOR page: answered 200. Its terms still decide what may be reused; read SOURCES.md before changing anything.")
    else:
        report.append("- Central Bank's EIBOR page: %s to a script, as expected. New months are added by hand (incoming/README.md)." % code)

    with open(os.path.join(ROOT, "data", "eibor_monthly.csv"), encoding="utf-8") as f:
        last = f.read().strip().splitlines()[-1].split(",")[0]
    report.append("- Monthly averages in the repository run to **%s**." % last)

    record_check(seen, time.strftime("%Y-%m-%d", time.gmtime()))
    print("\n".join(report))
    out = os.environ.get("GITHUB_OUTPUT")
    if out:
        with open(out, "a", encoding="utf-8") as f:
            f.write("changed=%s\n" % ("true" if changed else "false"))
            f.write("attention=%s\n" % ("true" if attention or changed else "false"))


if __name__ == "__main__":
    main()
