"""Dry scan of the Remotive feed: ONE request, nothing saved. Prints how many remote, US-eligible AR / finance roles match.

    python feed_dry_run.py

Exits non-zero when the request fails or returns no postings at all. HQ item p20261124jobs."""
import sys

import httpx

import source_remotive as rem


def main() -> int:
    r = httpx.get(rem.URL, params={"category": rem.CATEGORY}, headers=rem.HEADERS, timeout=30)
    print(f"HTTP {r.status_code}")
    r.raise_for_status()
    payload = r.json()
    allj = payload.get("jobs", [])
    print(f"{len(allj)} postings in category {rem.CATEGORY}")
    us = [j for j in allj if rem.US_OK.search(j.get("candidate_required_location") or "")]
    print(f"{len(us)} open to US candidates")
    hits = rem.parse(payload)
    print(f"{len(hits)} match a target search term in the title")
    for j in hits[:5]:
        print(f"   - {j.title} | {j.company} | {j.location} | {j.url}")
    for j in [x for x in us if x.get('title')][:3] if not hits else []:
        print(f"   (sample, no title match) {j['title']} | {j.get('company_name')}")
    return 0 if allj else 1


if __name__ == "__main__":
    sys.exit(main())
