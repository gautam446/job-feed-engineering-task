from jobfeed.feed import load, search, fresher_feed, is_fresher
from app import app


def test_search_pune_analyst_newest_first():
    r = search(load(), city="Pune", role_contains="analyst")
    assert r and all(j["city"] == "Pune" and "analyst" in j["title"].lower() for j in r)
    dates = [j["posted_on"] for j in r]
    assert dates == sorted(dates, reverse=True)


def test_search_city_alias_and_fresher_default():
    r = search(load(), city="bangalore")
    assert r and all(j["city"] == "Bengaluru" and is_fresher(j) for j in r)


def test_fresher_only_false_returns_more():
    assert len(search(load(), fresher_only=False)) > len(search(load()))


def test_search_matches_fresher_feed_when_unfiltered():
    assert len(search(load())) == len(fresher_feed(load()))


def test_endpoint():
    c = app.test_client()
    r = c.get("/jobs?city=Pune&q=analyst")
    assert r.status_code == 200 and isinstance(r.get_json(), list) and r.get_json()
    assert c.get("/jobs?q=zzzz").get_json() == []
