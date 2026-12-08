"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, os, re

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(path="data/jobs.json"):
    # Relative path works from any folder (e.g. when a server starts elsewhere).
    if not os.path.isabs(path) and not os.path.exists(path):
        path = os.path.join(_ROOT, path)
    with open(path) as f:
        return json.load(f)


def _clean(text):
    """Trim, collapse inner spaces, lowercase. Used for comparing, not for display."""
    return " ".join(str(text or "").split()).lower()


def normalize_city(city):
    c = " ".join(str(city or "").split())
    # Alias lookup ignores case, so 'bangalore' and 'Bangalore' both work.
    return CITY_ALIASES.get(c.lower(), c.title())


def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = str(experience or "").lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    # '0-2 yrs' accepts 0 years, so we want the LOWEST number = the first one.
    return int(nums[0]) if nums else None


def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job.get("experience"))
    return y is not None and y <= 1


def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city).
    Case and extra spaces are ignored, and 'Delhi' == 'New Delhi'.
    The url is not part of the key, so '?utm_source=...' copies are caught too."""
    seen, out = set(), []
    for j in jobs:
        k = (_clean(j.get("company")), _clean(j.get("title")), _clean(normalize_city(j.get("city"))))
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out


def fresher_feed(jobs):
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs) if is_fresher(j)]


def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Clean, filter and return jobs sorted newest first.

    city           -> matches after normalizing ('bangalore' finds Bengaluru posts)
    role_contains  -> case-insensitive text search in the title
    fresher_only   -> True keeps only 0-1 year posts
    """
    wanted_city = _clean(normalize_city(city)) if city and str(city).strip() else None
    query = _clean(role_contains) if role_contains else None

    out = []
    for j in dedupe(jobs):
        if fresher_only and not is_fresher(j):
            continue
        j = dict(j, city=normalize_city(j.get("city")))
        if wanted_city and _clean(j["city"]) != wanted_city:
            continue
        if query and query not in _clean(j.get("title")):
            continue
        out.append(j)
    # ISO dates (YYYY-MM-DD) sort correctly as text. Sort is stable, so ties keep file order.
    return sorted(out, key=lambda j: j.get("posted_on") or "", reverse=True)
