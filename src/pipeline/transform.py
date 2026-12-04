import logging

from cleaning import clean_orders

log = logging.getLogger("pipeline.transform")



def transform(raw):
    good, bad= clean_orders(raw)
    log.info(f"Transformed {len(good)} rows")
    good = good.assign(revenue=good["quantity"] * good["unit_price"],
                       order_data = good["order_date"].dt.strftime("%Y-%m-%d"))
    return good,bad