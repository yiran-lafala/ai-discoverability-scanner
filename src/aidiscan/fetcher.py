"""HTTP fetching layer built on httpx."""

from __future__ import annotations

import time
from dataclasses import dataclass

import httpx

DEFAULT_USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
)


@dataclass
class FetchResult:
    url: str
    final_url: str
    status_code: int
    text: str
    headers: dict[str, str]
    elapsed_ms: int
    error: str | None = None

    @property
    def ok(self) -> bool:
        return self.error is None and 200 <= self.status_code < 300


class Fetcher:
    def __init__(self, timeout: float = 20.0, user_agent: str = DEFAULT_USER_AGENT):
        # Note: no manual Accept-Encoding — httpx negotiates gzip/deflate/br
        # based on the decoders actually installed (brotli is a dependency).
        self._client = httpx.Client(
            timeout=timeout,
            follow_redirects=True,
            headers={
                "User-Agent": user_agent,
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
                "Accept-Language": "en-US,en;q=0.9",
            },
        )

    def close(self) -> None:
        self._client.close()

    def __enter__(self) -> "Fetcher":
        return self

    def __exit__(self, *args: object) -> None:
        self.close()

    def get(self, url: str, retries: int = 2) -> FetchResult:
        last_error: str | None = None
        for attempt in range(retries + 1):
            start = time.perf_counter()
            try:
                resp = self._client.get(url)
                elapsed = int((time.perf_counter() - start) * 1000)
                return FetchResult(
                    url=url,
                    final_url=str(resp.url),
                    status_code=resp.status_code,
                    text=resp.text,
                    headers={k: v for k, v in resp.headers.items()},
                    elapsed_ms=elapsed,
                )
            except httpx.HTTPError as exc:
                last_error = f"{type(exc).__name__}: {exc}"
                if attempt < retries:
                    time.sleep(0.8 * (attempt + 1))
        return FetchResult(
            url=url,
            final_url=url,
            status_code=0,
            text="",
            headers={},
            elapsed_ms=0,
            error=last_error,
        )
