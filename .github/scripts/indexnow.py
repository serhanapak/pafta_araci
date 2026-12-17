#!/usr/bin/env python3
"""Submit only sitemap URLs added/changed/removed by the current gh-pages push."""
import json
import os
import subprocess
import sys
import urllib.request
import xml.etree.ElementTree as ET

PREFIX = os.environ["INDEXNOW_SITE_PREFIX"]
SITEMAP = "sitemap.xml"
NS = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}

def urls_from_xml(data):
    root = ET.fromstring(data)
    return {el.text.strip() for el in root.findall("sm:url/sm:loc", NS) if el.text}

def current_urls():
    with open(SITEMAP, "rb") as f:
        return urls_from_xml(f.read())

def previous_urls(before):
    if not before or before == "0" or not os.path.exists(SITEMAP):
        return set()
    try:
        data = subprocess.check_output(["git", "show", f"{before}:{SITEMAP}"])
        return urls_from_xml(data)
    except subprocess.CalledProcessError:
        return set()

before, after = sys.argv[1:3]
if os.environ.get("INDEXNOW_INITIAL") == "true":
    before = "0"
old, new = previous_urls(before), current_urls()
changed_files = subprocess.check_output(
    ["git", "diff", "--name-only", before, after], text=True
).splitlines() if before and before != "0" else [SITEMAP]

# A sitemap modification means its complete URL set is authoritative. For an
# HTML-only change, notify that page when it is present in the sitemap.
if SITEMAP in changed_files:
    notify = sorted(old | new)
else:
    notify = sorted({PREFIX if p == "index.html" else
                     PREFIX.rstrip("/") + "/" + p.removesuffix("/index.html").lstrip("/") + "/"
                     for p in changed_files if p.endswith(".html")})
    notify = sorted(set(notify) & new)

if not notify:
    print("IndexNow: no sitemap URL changes to submit")
    raise SystemExit(0)

payload = json.dumps({
    "host": os.environ["INDEXNOW_HOST"],
    "key": os.environ["INDEXNOW_KEY"],
    "keyLocation": os.environ["INDEXNOW_KEY_LOCATION"],
    "urlList": notify,
}).encode()
request = urllib.request.Request(
    "https://api.indexnow.org/indexnow", data=payload,
    headers={"Content-Type": "application/json; charset=utf-8"}, method="POST"
)
try:
    with urllib.request.urlopen(request, timeout=30) as response:
        print(f"IndexNow: submitted={len(notify)} status={response.status}")
except urllib.error.HTTPError as error:
    print(f"IndexNow: submitted={len(notify)} status={error.code}")
    raise
