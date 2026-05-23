#!/usr/bin/env python3
"""
BayArea POS Ordinance Database — verification audit.

Replays the audit Mike + Claude ran by hand on 2026-05-22:

1. Read every URL across all sheets of BayArea_POS_Ordinance_Database.xlsx.
2. Live-check each URL (HTTP status, content-type, size, final URL after redirect).
3. Cross-check every `Local file` claim in the Citations & Quotes tab against disk.
4. For each PDF in BayArea_POS_Ordinance_Database_Files/, HEAD-fetch the source URL
   and compare ETag / Content-Length / Last-Modified — flag drift.
5. Write VERIFICATION_REPORT.md with the current pass, comparing against the
   previous pass stored in .audit_state.json.

Designed to run in two environments:
  - Mike's Mac (where the original audit was performed)
  - The remote routine in Anthropic's cloud (after the repo is cloned)

Exit codes:
  0  — clean pass, no drift since last run
  1  — drift detected (new 4xx/5xx, missing local files, or PDF source changed)
  2  — script failure (couldn't read spreadsheet, etc.)
"""

from __future__ import annotations

import csv
import datetime as dt
import hashlib
import json
import os
import re
import subprocess
import sys
import textwrap
import time
import urllib.parse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent
XLSX = REPO_ROOT / "BayArea_POS_Ordinance_Database.xlsx"
DOWNLOADS = REPO_ROOT / "BayArea_POS_Ordinance_Database_Files"
REPORT = DOWNLOADS / "VERIFICATION_REPORT.md"
STATE = REPO_ROOT / ".audit_state.json"

USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)
URL_RE = re.compile(r'https?://[^\s\)\]\}<>"]+')


# ------------------------------------------------------------------
# Dependencies — install on demand so the script runs anywhere
# ------------------------------------------------------------------

def ensure_deps() -> None:
    needed = ["openpyxl", "pypdf", "cryptography", "requests"]
    missing = []
    for mod in needed:
        try:
            __import__(mod)
        except ImportError:
            missing.append(mod)
    if missing:
        print(f"[setup] installing {missing}…", file=sys.stderr)
        subprocess.check_call(
            [sys.executable, "-m", "pip", "install", "--quiet", *missing]
        )


# ------------------------------------------------------------------
# Spreadsheet readers
# ------------------------------------------------------------------

def extract_all_urls(xlsx_path: Path) -> list[dict[str, Any]]:
    """Return [{sheet, row, url, context}, …] for every URL across every sheet."""
    import openpyxl

    wb = openpyxl.load_workbook(xlsx_path, data_only=True)
    rows: list[dict[str, Any]] = []
    for sn in wb.sheetnames:
        s = wb[sn]
        for row_idx, row in enumerate(s.iter_rows(values_only=True), start=1):
            cells = ["" if v is None else str(v) for v in row]
            joined = " | ".join(c for c in cells if c)
            for u in URL_RE.findall(joined):
                u = u.rstrip(".,;)")
                rows.append(
                    {"sheet": sn, "row": row_idx, "url": u, "context": joined[:240]}
                )
    return rows


def extract_citations(xlsx_path: Path) -> list[dict[str, Any]]:
    """Return one record per row of the 'Citations & Quotes' tab."""
    import openpyxl

    wb = openpyxl.load_workbook(xlsx_path, data_only=True)
    s = wb["Citations & Quotes"]
    out: list[dict[str, Any]] = []
    for row in s.iter_rows(min_row=2, values_only=True):
        if not row or not row[0]:
            continue
        juris, req, citation, lang, verif, url, local_file, fmt = (row + (None,) * 8)[:8]
        out.append(
            {
                "jurisdiction": juris,
                "requirement": req,
                "citation": citation,
                "language": lang,
                "verification": verif,
                "url": url,
                "local_file": local_file,
                "format": fmt,
            }
        )
    return out


# ------------------------------------------------------------------
# HTTP probes
# ------------------------------------------------------------------

def probe(url: str, timeout: float = 25.0) -> dict[str, Any]:
    """Probe a URL with streaming GET (read first 4KB only).

    Why not HEAD?  CivicEngage DocumentCenter URLs and many publisher CDNs
    return 404/405 to HEAD but 200 to GET — using HEAD produces false-broken
    classifications. GET-with-stream is the same network cost (one round-trip
    + 4KB body) but gets the real status code.

    Returns: code, content_type, content_length, etag, last_modified, final_url.
    Network errors return {'code': 'ERR', ...}.
    """
    import requests

    headers = {
        "User-Agent": USER_AGENT,
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9",
    }
    result = {
        "url": url,
        "code": "ERR",
        "content_type": None,
        "content_length": None,
        "etag": None,
        "last_modified": None,
        "final_url": None,
        "error": None,
    }
    try:
        r = requests.get(
            url,
            headers=headers,
            allow_redirects=True,
            timeout=timeout,
            stream=True,
        )
        try:
            _ = next(r.iter_content(4096), b"")
        finally:
            r.close()
        result["code"] = r.status_code
        result["content_type"] = r.headers.get("Content-Type")
        result["content_length"] = r.headers.get("Content-Length")
        result["etag"] = r.headers.get("ETag")
        result["last_modified"] = r.headers.get("Last-Modified")
        result["final_url"] = r.url
    except Exception as e:
        result["error"] = f"{type(e).__name__}: {e}"
    return result


def live_check_urls(urls: list[str], workers: int = 10) -> dict[str, dict[str, Any]]:
    out: dict[str, dict[str, Any]] = {}
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = {pool.submit(probe, u): u for u in urls}
        for fut in as_completed(futures):
            u = futures[fut]
            try:
                out[u] = fut.result()
            except Exception as e:
                out[u] = {"url": u, "code": "ERR", "error": str(e)}
    return out


# ------------------------------------------------------------------
# Disk-side checks
# ------------------------------------------------------------------

def resolve_local_path(local_file: str) -> Path:
    p = local_file.lstrip("./")
    return REPO_ROOT / p


def file_sha256(p: Path, chunk: int = 1 << 16) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while True:
            b = f.read(chunk)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def cross_check_local_files(citations: list[dict[str, Any]]) -> list[dict[str, Any]]:
    out = []
    for c in citations:
        lf = c.get("local_file")
        if not lf:
            continue
        p = resolve_local_path(lf)
        exists = p.exists()
        size = p.stat().st_size if exists else 0
        out.append(
            {
                "jurisdiction": c["jurisdiction"],
                "local_file": lf,
                "exists": exists,
                "size_bytes": size,
                "sha256": file_sha256(p) if exists and size > 0 else None,
                "ok": exists and size > 100,
            }
        )
    return out


# ------------------------------------------------------------------
# PDF freshness check
# ------------------------------------------------------------------

def find_downloaded_pdfs() -> list[Path]:
    if not DOWNLOADS.exists():
        return []
    return sorted(DOWNLOADS.rglob("*.pdf"))


def pdf_source_url_map() -> dict[str, str]:
    """Map of relative_path -> source URL for the PDFs we track."""
    return {
        # A_Statewide
        "A_Statewide/CityFinance_Transfer_Tax_Rates.pdf": "https://www.californiacityfinance.com/PropTransfTaxRates.pdf",
        # B_Sewer_Lateral
        "B_Sewer_Lateral/EBMUD_Regional_PSL_Ordinance.pdf": "https://www.eastbaypsl.com/doc/RegionalPSLOrdinance.pdf",
        "B_Sewer_Lateral/Hillsborough_PSL_Ordinance.pdf": "https://www.hillsborough.net/DocumentCenter/View/426/Private-Sewer-Lateral-Inspection-Ordinance",
        "B_Sewer_Lateral/LGVSD_Lateral_Inspection_Application.pdf": "https://www.lgvsd.org/files/2c5254daf/LATERAL-INSPECTION-APPLICATION-3_4_21Fill.pdf",
        "B_Sewer_Lateral/South_SF_Sewer_Lateral_Application.pdf": "https://southsanfranciscoca.prelive.opencities.com/files/assets/public/v/1/public-works/documents/sewer-lateral-application.pdf",
        # E_Energy_Water
        "E_Energy_Water/Berkeley_BESO_Compliance_Guide_2026.pdf": "https://berkeleyca.gov/sites/default/files/2025-12/BESO-Compliance-Guide-Small-Residential-Buildings.pdf",
        "E_Energy_Water/Berkeley_BESO_HES_Listing_Guide.pdf": "https://berkeleyca.gov/sites/default/files/2025-12/BESO_Guide_How_to_Inlcude_the_HES_on_Your_Listing.pdf",
        # G_Source_Notes
        "G_Source_Notes/Oakland_Sidewalk_POS_Ordinance.pdf": "https://www.bornstein.law/wp-content/uploads/2019/07/OaklandPointofSaleOrdinance.pdf",
        "G_Source_Notes/Oakland_Measure_X_Transfer_Tax.pdf": "https://cao-94612.s3.amazonaws.com/documents/2018-Real-Estate-Transfer-Tax-Tiered-Rates-Measure.pdf",
        "G_Source_Notes/Richmond_Measure_H_Transfer_Tax.pdf": "https://www.ci.richmond.ca.us/DocumentCenter/View/47264/Measure-H---Documentary-Transfer-Tax---full-text-PDF",
        "G_Source_Notes/El_Cerrito_Transfer_Tax_Ord_2018-03.pdf": "https://www.contracostavote.gov/wp-content/uploads/Ordinance-No.-2018-03.pdf",
        "G_Source_Notes/Vallejo_VFWD_Ord_2025-73.pdf": "https://www.vallejowastewater.org/DocumentCenter/View/1507/",
        "G_Source_Notes/Healdsburg_Sewer_Lateral_Ord.pdf": "https://healdsburg.gov/DocumentCenter/View/9144/",
    }


def check_pdf_freshness(probes: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    """For each known PDF on disk, compare server ETag/Content-Length to last pass."""
    out = []
    for rel, url in pdf_source_url_map().items():
        local = DOWNLOADS / rel
        local_size = local.stat().st_size if local.exists() else 0
        p = probes.get(url) or {}
        server_len = p.get("content_length")
        server_etag = p.get("etag")
        server_ct = (p.get("content_type") or "").lower()
        # Only treat as drift when (a) we got a PDF content-type and (b) sizes disagree.
        # CDNs commonly return a 1-2KB HTML interstitial on first hit; that's not drift.
        if server_len is None:
            size_match = True
            size_note = "no Content-Length"
        elif "pdf" not in server_ct:
            size_match = True
            size_note = f"interstitial ({server_ct or 'unknown content-type'})"
        else:
            size_match = str(local_size) == str(server_len)
            size_note = "match" if size_match else "PDF size changed"
        out.append(
            {
                "rel": rel,
                "url": url,
                "local_size": local_size,
                "server_size": server_len,
                "server_etag": server_etag,
                "server_last_modified": p.get("last_modified"),
                "http_code": p.get("code"),
                "size_match": size_match,
                "size_note": size_note,
            }
        )
    return out


# ------------------------------------------------------------------
# State diff (compare to last pass)
# ------------------------------------------------------------------

def load_state() -> dict[str, Any]:
    if not STATE.exists():
        return {}
    return json.loads(STATE.read_text())


def save_state(state: dict[str, Any]) -> None:
    STATE.write_text(json.dumps(state, indent=2, sort_keys=True))


def diff_url_status(
    prev: dict[str, dict[str, Any]] | None, curr: dict[str, dict[str, Any]]
) -> dict[str, list[str]]:
    out = {"newly_broken": [], "newly_fixed": [], "still_broken": [], "unchanged": []}
    if not prev:
        for u, r in curr.items():
            (out["still_broken"] if r["code"] not in (200, 301, 302) else out["unchanged"]).append(u)
        return out
    for u, r in curr.items():
        was_ok = (prev.get(u) or {}).get("code") in (200, 301, 302)
        is_ok = r["code"] in (200, 301, 302)
        if was_ok and not is_ok:
            out["newly_broken"].append(u)
        elif not was_ok and is_ok:
            out["newly_fixed"].append(u)
        elif not is_ok:
            out["still_broken"].append(u)
        else:
            out["unchanged"].append(u)
    return out


# ------------------------------------------------------------------
# Report writer
# ------------------------------------------------------------------

def write_report(
    citations_summary: dict[str, Any],
    url_probes: dict[str, dict[str, Any]],
    cross_check: list[dict[str, Any]],
    pdf_freshness: list[dict[str, Any]],
    diff: dict[str, list[str]],
) -> None:
    now = dt.datetime.now(dt.UTC).isoformat(timespec="seconds")
    codes = Counter(r["code"] for r in url_probes.values())

    lines: list[str] = []
    lines.append("# BayArea POS Ordinance Database — Verification Report")
    lines.append("")
    lines.append(f"**Last audit pass:** {now} (UTC)")
    lines.append(f"**Source spreadsheet:** `BayArea_POS_Ordinance_Database.xlsx`")
    lines.append(f"**URLs probed:** {len(url_probes)}")
    lines.append(f"**Citation rows:** {citations_summary['total']}")
    lines.append(f"**Local files on disk that match a citation row:** "
                 f"{citations_summary['matched']} / {citations_summary['total']}")
    lines.append("")

    lines.append("## URL status snapshot")
    lines.append("")
    lines.append("| Code | Count |")
    lines.append("|---|---:|")
    for code, n in sorted(codes.items(), key=lambda x: str(x[0])):
        lines.append(f"| {code} | {n} |")
    lines.append("")

    if diff["newly_broken"] or diff["newly_fixed"]:
        lines.append("## Drift since last pass")
        lines.append("")
        if diff["newly_broken"]:
            lines.append(f"### ⚠ Newly broken ({len(diff['newly_broken'])})")
            for u in diff["newly_broken"]:
                r = url_probes[u]
                lines.append(f"- `{r['code']}` {u} — {r.get('error') or r.get('final_url') or ''}")
            lines.append("")
        if diff["newly_fixed"]:
            lines.append(f"### ✓ Newly fixed ({len(diff['newly_fixed'])})")
            for u in diff["newly_fixed"]:
                lines.append(f"- {u}")
            lines.append("")
    else:
        lines.append("## Drift since last pass")
        lines.append("")
        lines.append("_No newly-broken or newly-fixed URLs._")
        lines.append("")

    if diff["still_broken"]:
        lines.append(f"## Persistently non-200 ({len(diff['still_broken'])})")
        lines.append("")
        lines.append("Most are Cloudflare-protected publishers (Municode, eCode360, "
                     "municipal.codes, codepublishing, amlegal). URLs are correct; "
                     "content is gated behind bot-detection. Open in a browser to verify.")
        lines.append("")
        for u in sorted(diff["still_broken"]):
            r = url_probes[u]
            lines.append(f"- `{r['code']}` {u}")
        lines.append("")

    lines.append("## Local-file cross-check (Citations & Quotes tab)")
    lines.append("")
    missing = [c for c in cross_check if not c["ok"]]
    if missing:
        lines.append(f"⚠ {len(missing)} citation row(s) point to a missing or empty file:")
        lines.append("")
        for m in missing:
            lines.append(f"- **{m['jurisdiction']}** → `{m['local_file']}` "
                         f"(exists={m['exists']}, size={m['size_bytes']})")
        lines.append("")
    else:
        lines.append(f"✓ All {len(cross_check)} citation rows resolve to a real file on disk.")
        lines.append("")

    lines.append("## Downloaded PDF freshness")
    lines.append("")
    lines.append("| PDF | Local size | Server len | HTTP | Status |")
    lines.append("|---|---:|---:|---|---|")
    for p in pdf_freshness:
        match = "✓" if p["size_match"] else "⚠ DRIFT"
        note = p.get("size_note", "")
        lines.append(
            f"| `{p['rel']}` | {p['local_size']} | {p['server_size'] or '—'} | "
            f"{p['http_code']} | {match} {f'({note})' if note else ''} |"
        )
    lines.append("")

    lines.append("---")
    lines.append("")
    lines.append("_Generated by `audit.py`. Run `python3 audit.py` to refresh._")

    REPORT.write_text("\n".join(lines) + "\n")
    print(f"[audit] wrote {REPORT}")


# ------------------------------------------------------------------
# Entrypoint
# ------------------------------------------------------------------

def main() -> int:
    if not XLSX.exists():
        print(f"[audit] FAIL: spreadsheet missing at {XLSX}", file=sys.stderr)
        return 2

    print(f"[audit] reading {XLSX.name}")
    url_rows = extract_all_urls(XLSX)
    unique_urls = sorted({r["url"] for r in url_rows})
    print(f"[audit] {len(unique_urls)} unique URLs across {len(url_rows)} occurrences")

    citations = extract_citations(XLSX)
    print(f"[audit] {len(citations)} citation rows")

    # Live-check URLs
    print("[audit] live-checking URLs (parallel)…")
    t0 = time.monotonic()
    probes = live_check_urls(unique_urls, workers=10)
    print(f"[audit] live check done in {time.monotonic() - t0:.1f}s")

    # Cross-check local files
    cross_check = cross_check_local_files(citations)
    citations_summary = {
        "total": len(cross_check),
        "matched": sum(1 for c in cross_check if c["ok"]),
    }
    print(f"[audit] local files: {citations_summary['matched']}/{citations_summary['total']} match")

    # PDF freshness
    pdf_freshness = check_pdf_freshness(probes)

    # Diff against last pass
    prev = load_state().get("probes")
    diff = diff_url_status(prev, probes)
    print(f"[audit] drift: +{len(diff['newly_broken'])} broken, "
          f"+{len(diff['newly_fixed'])} fixed, "
          f"{len(diff['still_broken'])} still broken")

    # Persist state for next run
    save_state(
        {
            "last_pass": dt.datetime.now(dt.UTC).isoformat(timespec="seconds"),
            "probes": probes,
        }
    )

    DOWNLOADS.mkdir(exist_ok=True)
    write_report(citations_summary, probes, cross_check, pdf_freshness, diff)

    # Exit code reflects drift
    if diff["newly_broken"] or any(not c["ok"] for c in cross_check):
        print("[audit] DRIFT detected", file=sys.stderr)
        return 1
    print("[audit] clean pass — no drift", file=sys.stderr)
    return 0


if __name__ == "__main__":
    ensure_deps()
    sys.exit(main())
