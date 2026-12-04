import json
from pathlib import Path
import requests

BASE_URL = "http://localhost:8000"

def fetch_page(page, page_size=250):
    r = requests.get(f"{BASE_URL}/orders", params={"page": page, "page_size": page_size}, timeout=5)
    r.raise_for_status()
    return r.json()

def fetch_all_orders():
    page, pages = 1,1
    while page <= pages:
        data = fetch_page(page)
        yield from data["data"]
        pages = data["pages"]
        page += 1

if __name__ == "__main__":
    out = Path("data/api/orders.json")
    out.parent.mkdir(exist_ok=True, parents=True)

    with out.open("w") as f:
        for order in fetch_all_orders():
            f.write(json.dumps(order) + "\n")
    print(f"Saved {len(order)} rows to {out}", flush=True)  