import logging
import pandas

from ingest import fetch_all

log = logging.getLogger("pipeline.extract")


def extract():
    rows = list(fetch_all())
    log.info(f"Extracted {len(rows)} rows")
    return pandas.DataFrame(rows)