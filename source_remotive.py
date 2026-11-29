"""
Remotive adapter: a free, keyless feed of REMOTE jobs, off by default (HQ item p20261124jobs).

Why remote only: Remotive lists no on-site Tampa Bay or Jacksonville jobs. A match here is a work-from-home role
open to US candidates, which suits AR, cash application and payment posting work.

Terms (github.com/remotive-com/remote-jobs-api): at most 4 fetches a day and 2 a minute, jobs are 24 hours delayed,
every job must link back to its Remotive URL with Remotive named as the source, and the jobs must not be passed on to
other job sites. So this makes ONE request a scan (the finance category), filters locally, and keeps the Remotive link.

    https://remotive.com/api/remote-jobs?category=finance-legal
"""

from __future__ import annotations

import logging
import re

import httpx

from job_profile import SEARCH_TRACKS
from scoring import Job

log = logging.getLogger(__name__)

URL = "https://remotive.com/api/remote-jobs"
CATEGORY = "finance-legal"
ENABLED = False          # stays off until the dry run shows matches above 0 and the owner turns it on
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; creation-job-scanner)", "Accept": "application/json"}
US_OK = re.compile(r"usa|united states|\bus\b|americas|north america|worldwide|anywhere", re.I)


def available() -> bool:
    return ENABLED


def _text(html: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html or "")).strip()


def _wanted_terms() -> list[str]:
    return [q for q in SEARCH_TRACKS["direct"]["queries"] + SEARCH_TRACKS["stretch"]["queries"]]


def matches(title: str, terms: list[str]) -> bool:
    """A posting matches when every word of at least one search term appears in its title."""
    t = (title or "").lower()
    return any(all(w in t for w in term.split()) for term in terms)


def parse(payload: dict, terms: list[str] | None = None) -> list[Job]:
    """Remotive's response to Jobs: US-eligible remote roles whose title matches a target search. Pure function."""
    terms = terms if terms is not None else _wanted_terms()
    jobs: list[Job] = []
    for item in (payload or {}).get("jobs", []) or []:
        title = (item.get("title") or "").strip()
        url = item.get("url") or ""
        where = item.get("candidate_required_location") or ""
        if not title or not url or not US_OK.search(where) or not matches(title, terms):
            continue
        jobs.append(Job(
            source="remotive", external_id=str(item.get("id", "")), title=title,
            company=(item.get("company_name") or "").strip(), location=f"Remote ({where})", url=url,
            description=_text(item.get("description", "")), posted_at=item.get("publication_date"),
            metro="remote", track="direct",
        ))
    return jobs


def fetch() -> list[Job]:
    try:
        r = httpx.get(URL, params={"category": CATEGORY}, headers=HEADERS, timeout=30)
        r.raise_for_status()
        jobs = parse(r.json())
    except Exception as e:  # noqa: BLE001 -- a dead source must not kill the scan
        log.error("Remotive fetch failed: %s", e)
        return []
    log.info("Remotive -> %d matching remote jobs", len(jobs))
    return jobs
