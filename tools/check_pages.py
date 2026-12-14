"""Validate public metadata and optionally prepare an isolated Pages artifact."""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import tomllib
import xml.etree.ElementTree as ET
from urllib.parse import urljoin

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "website"
BASE = "https://serhanapak.github.io/pafta_araci/"


def check_links(url, text):
    path = url.removeprefix(BASE)
    lang = path.split("/")[0] if path.startswith(("tr/", "sv/")) else "en"
    suffix = path if lang == "en" else path[3:]
    assert f'<html lang="{lang}">' in text, url
    expected = {key: BASE + prefix + suffix for key, prefix in
                [("en", ""), ("tr", "tr/"), ("sv", "sv/"), ("x-default", "")]}
    links = re.findall(r'<link rel="alternate" hreflang="([^"]+)" href="([^"]+)"', text)
    assert len(links) == 4 and dict(links) == expected, url
    assert text.count('rel="canonical"') == 1 and f'rel="canonical" href="{url}"' in text, url
    assert "noindex" not in text.lower(), url


def check():
    citation = json.loads((ROOT / "CITATION.cff").read_text())
    code = json.loads((ROOT / "codemeta.json").read_text())
    version = citation["version"]
    package = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]["version"]
    assert re.sub(r"-beta\.(\d+)$", r"b\1", version) == package
    assert code["version"] == version and code["datePublished"] == citation["date-released"]
    author = citation["authors"][0]
    name = author["given-names"] + " " + author["family-names"]
    orcid = author["orcid"]
    assert orcid == "https://orcid.org/0009-0004-6143-4635", "Unexpected creator ORCID"
    assert orcid in (SITE / "llms.txt").read_text()
    for file in ("README.md", "README.tr.md"):
        readme = (ROOT / file).read_text()
        assert f"]({orcid})" in readme, file
        assert name in readme and "releases/tag/v" + version in readme
        assert "https://awesome-aeco.org/badges/featured-in-awesome-aeco.svg" in readme
    assert citation["url"] == code["url"] == BASE
    assert citation["repository-code"] == code["codeRepository"]
    assert code["author"][0]["@id"] == BASE + "about/#creator"
    assert code["@context"][-1]["@vocab"] == "http://schema.org/"
    root = ET.parse(SITE / "sitemap.xml").getroot()
    ns = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
    assert root.tag == ns + "urlset"
    assert all(entry.tag == ns + "url" and len(entry.findall(ns + "loc")) == 1 for entry in root)
    urls = [entry.findtext(ns + "loc") for entry in root]
    assert urls and all(url.startswith(BASE) and url.endswith("/") for url in urls)
    verify = SITE / "google61ae192160983e4c.html"
    assert verify.read_text().strip() == "google-site-verification: " + verify.name
    key, = SITE.glob("????????????????????????????????.txt")
    assert re.fullmatch(r"[0-9a-f]{32}", key.stem) and key.read_text().strip() == key.stem
    assert len(urls) == len(set(urls))
    assert "Sitemap: " + BASE + "sitemap.xml" in (SITE / "robots.txt").read_text()
    pages = {urljoin(BASE, str(p.relative_to(SITE))[:-10]): p for p in SITE.rglob("index.html")}
    assert set(urls) == set(pages)
    titles = set()
    for url, page in pages.items():
        text = page.read_text()
        title = re.search(r"<title>(.+?)</title>", text)[1]
        assert title not in titles and text.count("<h1>") == 1, page
        titles.add(title)
        check_links(url, text)

        assert f'property="og:url" content="{url}"' in text
        for tag in ("og:image", "og:title", "og:description", "description", "author"):
            assert re.search(f'(?:property|name)="{tag}" content="[^"]+"', text), page
        for target in re.findall(r'(?:href|src)="([^"]+)"|property="og:image" content="([^"]+)"', text):
            link = urljoin(url, target[0] or target[1]).split("#")[0]
            if link.startswith(BASE):
                assert link in pages or (SITE / link[len(BASE):]).is_file(), (page, link)
        graph = json.loads(re.search(r'ld\+json">(.*?)</script>', text)[1])["@graph"]
        nodes = {v["@type"]: v for v in graph}
        person = nodes["Person"]
        assert person == code["author"][0] and person["name"] == name
        assert person["affiliation"]["name"] == author["affiliation"]
        assert orcid in person["sameAs"], page
        identifier = person["identifier"]
        assert identifier["propertyID"] == "ORCID" and identifier["url"] == orcid, page
        assert identifier["value"] == orcid.rsplit("/", 1)[1], page
        if page.parent.name == "about":
            assert f'href="{orcid}"' in text, page
        for kind in ("SoftwareApplication", "SoftwareSourceCode"):
            app = nodes[kind]
            assert app["softwareVersion"] == version
            assert app["author"] == app["creator"] == {"@id": person["@id"]}
        assert nodes["SoftwareSourceCode"]["codeRepository"] == citation["repository-code"]
        assert nodes["SoftwareApplication"]["downloadUrl"].endswith("/tag/v" + version)
    print(f"{len(pages)} pages verified for {version} · {name}")


def build(output):
    tags = []
    for variable, name in (("GOOGLE_SITE_VERIFICATION", "google-site-verification"),
                           ("BING_SITE_VERIFICATION", "msvalidate.01")):
        token = os.environ.get(variable, "")
        if token:
            if not re.fullmatch(r"[A-Za-z0-9_-]+", token):
                raise ValueError(f"Invalid content value for {variable}")
            tags.append(f'<meta name="{name}" content="{token}">')
    shutil.copytree(SITE, output)
    if tags:
        home = output / "index.html"
        home.write_text(home.read_text().replace("</head>", "".join(tags) + "</head>"))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without Python optimization")
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    check()
    if args.output:
        build(args.output)
