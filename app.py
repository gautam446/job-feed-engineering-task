"""HTTP API.  Run:  flask --app app run      (or)  gunicorn app:app
GET /jobs?city=Pune&q=analyst[&fresher_only=false]  ->  JSON list, newest first."""
from flask import Flask, jsonify, request
from jobfeed.feed import load, search

app = Flask(__name__)
JOBS = load()  # loaded once at startup


@app.get("/")
def index():
    return jsonify(service="job-feed", try_it="/jobs?city=Pune&q=analyst")


@app.get("/jobs")
def jobs():
    fresher_only = request.args.get("fresher_only", "true").strip().lower() not in ("false", "0", "no")
    result = search(
        JOBS,
        city=request.args.get("city"),
        role_contains=request.args.get("q"),
        fresher_only=fresher_only,
    )
    resp = jsonify(result)
    resp.headers["Access-Control-Allow-Origin"] = "*"  # lets a browser page call it
    return resp
