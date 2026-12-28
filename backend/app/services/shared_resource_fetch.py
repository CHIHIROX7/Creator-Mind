"""Fetch text from the curated shared-resource pages for private RAG indexing."""

from datetime import UTC, datetime
from functools import lru_cache
from html.parser import HTMLParser
from urllib.parse import unquote, urljoin, urlsplit

import httpx

ALLOWED_HOSTS = {
    "en.wikibooks.org",
    "www.metmuseum.org",
    "www.europeana.eu",
    "docs.python.org",
    "openstax.org",
    "help.openstax.org",
    "creativecommons.org",
    "science.nasa.gov",
    "www.nasa.gov",
    "www.gutenberg.org",
    "www.si.edu",
    "en.wikipedia.org",
}
MAX_PAGE_BYTES = 3 * 1024 * 1024
MAX_PAGE_CHARS = 120_000


class _VisibleText(HTMLParser):
    _ignored = {"head", "script", "style", "noscript", "svg", "nav", "header", "footer", "aside", "form"}
    _blocks = {"address", "article", "blockquote", "br", "dd", "div", "h1", "h2", "h3", "h4", "li", "main", "p", "section", "table", "td", "th", "tr"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self.ignored_depth = 0
        self.ignored_tags: list[str] = []

    def handle_starttag(self, tag: str, attrs) -> None:
        if self.ignored_depth:
            if tag in self._ignored:
                self.ignored_depth += 1
                self.ignored_tags.append(tag)
            return
        if tag in self._ignored:
            self.ignored_depth = 1
            self.ignored_tags = [tag]
        elif tag in self._blocks:
            self.parts.append("\n")

    def handle_endtag(self, tag: str) -> None:
        if self.ignored_depth:
            if tag == self.ignored_tags[-1]:
                self.ignored_tags.pop()
                self.ignored_depth -= 1
        elif tag in self._blocks:
            self.parts.append("\n")

    def handle_data(self, data: str) -> None:
        if not self.ignored_depth and data.strip():
            self.parts.append(data.strip())

    def text(self) -> str:
        lines = [" ".join(line.split()) for line in " ".join(self.parts).splitlines()]
        return "\n".join(line for line in lines if line)


def _validate_url(url: str) -> None:
    parsed = urlsplit(url)
    if (
        parsed.scheme != "https"
        or parsed.hostname not in ALLOWED_HOSTS
        or parsed.username is not None
        or parsed.password is not None
        or parsed.port not in (None, 443)
    ):
        raise ValueError("共享素材来源不在允许的开放资源站点中")


@lru_cache(maxsize=128)
def fetch_shared_resource(url: str) -> tuple[str, str]:
    _validate_url(url)
    parsed_url = urlsplit(url)
    if parsed_url.hostname == "en.wikipedia.org" and parsed_url.path.startswith("/wiki/"):
        title = unquote(parsed_url.path.removeprefix("/wiki/")).replace("_", " ")
        try:
            response = httpx.get(
                "https://en.wikipedia.org/w/api.php",
                params={"action": "query", "prop": "extracts", "explaintext": 1, "titles": title, "format": "json"},
                headers={"User-Agent": "CreatorMind/1.0 (https://github.com/howbirdfly/Creator-Mind)"},
                timeout=httpx.Timeout(15, connect=5),
            )
            response.raise_for_status()
            pages = response.json()["query"]["pages"].values()
            text = next(iter(pages), {}).get("extract", "")[:MAX_PAGE_CHARS].strip()
        except (httpx.HTTPError, ValueError, KeyError, StopIteration) as exc:
            raise ValueError("暂时无法读取原始资料网页，请稍后重试或直接打开来源链接") from exc
        if len(text) < 120:
            raise ValueError("来源网页未提取到足够文字，请直接打开来源链接查看")
        return text, datetime.now(UTC).isoformat()
    try:
        with httpx.Client(
            timeout=httpx.Timeout(15, connect=5),
            follow_redirects=False,
            headers={"User-Agent": "CreatorMind/1.0 (shared open-resource reader)"},
        ) as client:
            current_url = url
            for _ in range(4):
                with client.stream("GET", current_url) as response:
                    if response.status_code in {301, 302, 303, 307, 308}:
                        location = response.headers.get("location")
                        if not location:
                            raise ValueError("来源网页重定向信息缺失")
                        current_url = urljoin(current_url, location)
                        _validate_url(current_url)
                        continue
                    response.raise_for_status()
                    media_type = response.headers.get("content-type", "").split(";", 1)[0].lower()
                    if media_type not in {"text/html", "text/plain", "application/xhtml+xml"}:
                        raise ValueError("该资源链接没有可索引的网页文字")
                    if int(response.headers.get("content-length", "0") or 0) > MAX_PAGE_BYTES:
                        raise ValueError("来源网页超过读取上限")
                    chunks = []
                    size = 0
                    for chunk in response.iter_bytes():
                        size += len(chunk)
                        if size > MAX_PAGE_BYTES:
                            raise ValueError("来源网页超过读取上限")
                        chunks.append(chunk)
                    page = b"".join(chunks).decode(response.encoding or "utf-8", errors="replace")
                    break
            else:
                raise ValueError("来源网页重定向次数过多")
    except httpx.HTTPError as exc:
        raise ValueError("暂时无法读取原始资料网页，请稍后重试或直接打开来源链接") from exc

    if media_type == "text/plain":
        text = "\n".join(line.strip() for line in page.splitlines() if line.strip())
    else:
        parser = _VisibleText()
        parser.feed(page)
        text = parser.text()
    text = text[:MAX_PAGE_CHARS].strip()
    if len(text) < 120:
        raise ValueError("来源网页未提取到足够文字，请直接打开来源链接查看")
    return text, datetime.now(UTC).isoformat()
