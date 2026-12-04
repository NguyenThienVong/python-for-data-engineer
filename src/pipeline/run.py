import argparse
import logging
import time
from src.pipeline.extract import extract
from src.pipeline.transform import transform 
from src.pipeline.load import load

log = logging.getLogger("pipeline.run")


def main():
    parser = argparse.ArgumentParser(description="Run the ETL pipeline")
    parser.add_argument("--db", default="data/warehouse.db")
    parser.add_argument("--rejected", default="data/api/rejected.csv")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
    start = time.perf_counter()
    raw = extract()
    good, bad = transform(raw)
    bad.to_csv(args.rejected, index=False)
    load(good, args.db)
    log.info(f"Pipeline completed in {time.perf_counter() - start:.2f} seconds")

if __name__ == "__main__":
    main()
