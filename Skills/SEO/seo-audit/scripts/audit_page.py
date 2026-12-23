"""Audita señales SEO básicas de una URL pública. Solo biblioteca estándar."""

from __future__ import annotations

import json
import sys
import urllib.error
import urllib.request
from html.parser import HTMLParser
from typing import Any
from urllib.parse import urljoin, urlparse


class PageParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.title = ""
        self._in_title = False
        self.metas: list[dict[str, str]] = []
        self.links: list[dict[str, str]] = []
        self.h1: list[str] = []
        self._in_h1 = False
        self._h1_text: list[str] = []
        self.json_ld = 0
        self._in_json_ld = False
        self.html_lang = ""
        self.images_without_alt = 0
        self.images = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        data = {key: value or "" for key, value in attrs}
        if tag == "html":
            self.html_lang = data.get("lang", "")
        elif tag == "title":
            self._in_title = True
        elif tag == "meta":
            self.metas.append(data)
        elif tag == "link":
            self.links.append(data)
        elif tag == "h1":
            self._in_h1 = True
            self._h1_text = []
        elif tag == "script" and data.get("type", "").lower() == "application/ld+json":
            self.json_ld += 1
            self._in_json_ld = True
        elif tag == "img":
            self.images += 1
            if "alt" not in data:
                self.images_without_alt += 1

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self._in_title = False
        elif tag == "h1" and self._in_h1:
            self.h1.append("".join(self._h1_text).strip())
            self._in_h1 = False
        elif tag == "script":
            self._in_json_ld = False

    def handle_data(self, data: str) -> None:
        if self._in_title:
            self.title += data
        if self._in_h1:
            self._h1_text.append(data)


def meta_content(parser: PageParser, name: str) -> str:
    for meta in parser.metas:
        if meta.get("name", "").lower() == name or meta.get("property", "").lower() == name:
            return meta.get("content", "")
    return ""


def canonical(parser: PageParser) -> str:
    for link in parser.links:
        rel = {part.strip().lower() for part in link.get("rel", "").split()}
        if "canonical" in rel:
            return link.get("href", "")
    return ""


def fetch(url: str) -> tuple[int, str, str, dict[str, str]]:
    request = urllib.request.Request(url, headers={"User-Agent": "Skills-SEO-audit/1.0"})
    with urllib.request.urlopen(request, timeout=20) as response:
        body = response.read(1_500_000).decode("utf-8", errors="replace")
        headers = {key.lower(): value for key, value in response.headers.items()}
        return response.status, response.geturl(), body, headers


def probe(url: str) -> dict[str, Any]:
    try:
        status, final_url, body, headers = fetch(url)
    except urllib.error.HTTPError as exc:
        return {"url": url, "ok": False, "status": exc.code, "error": str(exc)}
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        return {"url": url, "ok": False, "error": str(exc)}

    parser = PageParser()
    parser.feed(body)
    robots = meta_content(parser, "robots")
    findings: list[str] = []
    if not parser.title.strip():
        findings.append("falta title")
    if not meta_content(parser, "description"):
        findings.append("falta meta description")
    if not canonical(parser):
        findings.append("falta canonical")
    if "noindex" in robots.lower() or "noindex" in headers.get("x-robots-tag", "").lower():
        findings.append("noindex presente")
    if len(parser.h1) != 1:
        findings.append(f"h1 count={len(parser.h1)}")
    if not parser.html_lang:
        findings.append("falta lang en html")
    if parser.images_without_alt:
        findings.append(f"imagenes sin alt={parser.images_without_alt}")
    if parser.json_ld == 0:
        findings.append("sin JSON-LD en el HTML inicial")

    origin = f"{urlparse(final_url).scheme}://{urlparse(final_url).netloc}"
    extras = {}
    for path in ("/robots.txt", "/sitemap.xml"):
        try:
            extra_status, _, extra_body, _ = fetch(urljoin(origin, path))
            extras[path] = {"status": extra_status, "bytes": len(extra_body)}
        except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, OSError) as exc:
            extras[path] = {"error": str(exc)}

    return {
        "url": url,
        "final_url": final_url,
        "status": status,
        "title": parser.title.strip(),
        "description": meta_content(parser, "description"),
        "canonical": canonical(parser),
        "robots": robots,
        "x_robots_tag": headers.get("x-robots-tag", ""),
        "lang": parser.html_lang,
        "h1": parser.h1,
        "json_ld_blocks": parser.json_ld,
        "images": parser.images,
        "images_without_alt": parser.images_without_alt,
        "origin_files": extras,
        "findings": findings,
        "note": "El HTML inicial puede no incluir schema inyectado por JavaScript.",
    }


def main() -> int:
    if len(sys.argv) != 2:
        sys.stderr.write("uso: py -3 audit_page.py https://example.com/\n")
        return 2
    json.dump(probe(sys.argv[1]), sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
