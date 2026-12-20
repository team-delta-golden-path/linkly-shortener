"""Linkly shortener: turns long URLs into short codes and redirects them.

POST /links      {"url": "https://..."}  ->  201 {"code": "...", "short_url": "..."}
GET  /<code>     ->  307 redirect to the original URL, 404 if unknown
GET  /healthz    ->  200 "ok", used by the chart's readiness and liveness probes

Links are kept in memory, so they are lost when the pod restarts.
"""

import logging
import secrets
import string
import threading

import uvicorn
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import PlainTextResponse, RedirectResponse
from pydantic import BaseModel, Field, HttpUrl

PORT = 8080
CODE_LENGTH = 6
ALPHABET = string.ascii_letters + string.digits

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("linkly-shortener")

app = FastAPI(title="Linkly shortener")

links: dict[str, str] = {}
links_lock = threading.Lock()


class LinkRequest(BaseModel):
    url: HttpUrl = Field(description="The long URL to shorten. Must start with http:// or https://")


class LinkResponse(BaseModel):
    code: str
    short_url: str
    url: str


def new_code() -> str:
    return "".join(secrets.choice(ALPHABET) for _ in range(CODE_LENGTH))


@app.get("/healthz", response_class=PlainTextResponse)
def healthz() -> str:
    return "ok"


@app.post("/links", status_code=201, response_model=LinkResponse)
def create_link(body: LinkRequest, request: Request) -> LinkResponse:
    url = str(body.url)
    if len(url) > 2048:
        raise HTTPException(status_code=422, detail="URL is longer than 2048 characters")

    with links_lock:
        code = new_code()
        while code in links:
            code = new_code()
        links[code] = url

    short_url = f"{str(request.base_url).rstrip('/')}/{code}"
    log.info("created code=%s", code)
    return LinkResponse(code=code, short_url=short_url, url=url)


@app.get("/{code}")
def follow_link(code: str) -> RedirectResponse:
    url = links.get(code)
    if url is None:
        raise HTTPException(status_code=404, detail="Short link not found")
    log.info("redirect code=%s", code)
    return RedirectResponse(url, status_code=307)


if __name__ == "__main__":
    # Access logs are off so the probes hitting /healthz every few seconds don't flood the logs.
    # proxy_headers lets the short URL use https and the real host behind Traefik.
    # Only Traefik and monitoring can reach the pod (the chart's NetworkPolicy), so trusting forwarded headers is safe.
    uvicorn.run(app, host="0.0.0.0", port=PORT, proxy_headers=True, forwarded_allow_ips="*", access_log=False)
