import json
import logging
import os
from pathlib import Path
import tomllib
import time
import requests


log = logging.getLogger("ingest")

with open("config.toml", "rb") as f:
    config = tomllib.load(f)
BASE_URL = os.environ.get("API_URL", config["api"]["base_url"])

def retry(func, attempts, base_delay):
    for attempt in range(1, attempts + 1):
        try:
            return func()
        except (requests.ConnectionError, requests.HTTPError) as e:
            log.warning(f"Attempt {attempt} failed: {e}")
            if attempt == attempts:
                raise
            delay = base_delay * (2 ** (attempt - 1))
            log.warning(f"Retrying in {delay} seconds...")
            time.sleep(delay)


def fetch_page(page, page_size=250):
    r = requests.get(f"{BASE_URL}/orders", params={"page": page, "page_size": page_size}, timeout=config["api"]["timeout"])
    r.raise_for_status()
    return r.json()

def fetch_all():
    page, pages =1,1
    size = config["api"]["page_size"]
    while page <= pages:
        body = retry(lambda: fetch_page(page, size), **config["retry"])
        pages = body["pages"]
        log.info(f"Fetched page {page}/{pages} with {len(body['data'])} rows")
        yield from body["data"]
        page += 1

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
    out = Path(config["api"]["path"])
    out.parent.mkdir(exist_ok=True, parents=True)
    rows = list(fetch_all())
    with out.open("w") as f:
        for row in rows:
            f.write(json.dumps(row) + "\n")
    log.info(f"Saved {len(rows)} rows to {out}")