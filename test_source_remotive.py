import source_remotive as rem

PAYLOAD = {"jobs": [
    {"id": 1, "title": "Cash Application Specialist", "company_name": "Acme", "url": "https://remotive.com/j/1",
     "candidate_required_location": "USA Only", "description": "<p>Apply payments</p>", "publication_date": "2026-11-27"},
    {"id": 2, "title": "Accounts Receivable Specialist", "company_name": "B", "url": "https://remotive.com/j/2",
     "candidate_required_location": "Germany", "description": ""},
    {"id": 3, "title": "Senior Tax Attorney", "company_name": "C", "url": "https://remotive.com/j/3",
     "candidate_required_location": "Worldwide", "description": ""},
]}


def test_keeps_us_eligible_title_matches_with_remotive_link():
    jobs = rem.parse(PAYLOAD)
    assert [j.external_id for j in jobs] == ["1"]
    assert jobs[0].url == "https://remotive.com/j/1" and jobs[0].source == "remotive" and "Apply payments" in jobs[0].description


def test_off_by_default():
    assert rem.available() is False
