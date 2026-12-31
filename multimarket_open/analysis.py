"""Read-only, descriptive analysis of locally supplied market observations."""
from collections import defaultdict
from decimal import Decimal, InvalidOperation
from statistics import median
import datetime as dt

from .core import norm, readstamp

FIELDS = ("collection", "market", "model", "backdrop", "symbol")


def decimal_price(value):
    """Reject booleans, invalid, nonfinite and nonpositive values."""
    if isinstance(value, bool):
        raise ValueError("Invalid price")
    try:
        price = Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError):
        raise ValueError("Invalid price") from None
    if not price.is_finite() or price <= 0:
        raise ValueError("Price must be finite and positive")
    return price


def timestamp(value):
    if type(value) is int and value > 0:
        return value
    if isinstance(value, str):
        result = readstamp(value)
        if result:
            return result
    raise ValueError("Timestamp must be a positive Unix timestamp or timezone-aware ISO-8601")


def normalize(row):
    """Convert a local source record to the common schema."""
    if not isinstance(row, dict):
        raise ValueError("Expected an object")
    out = {}
    for key in FIELDS:
        value = row.get(key)
        if not isinstance(value, str) or not norm(value) or len(value) > 160:
            raise ValueError(f"Missing or invalid {key}")
        out[key] = norm(value)
    serial = row.get("serial", row.get("n"))
    if type(serial) is not int or not 1 <= serial <= 10**12:
        raise ValueError("Invalid serial")
    if row.get("kind") not in {"sale", "ask"}:
        raise ValueError("kind must be sale or ask")
    currency = row.get("currency")
    if not isinstance(currency, str) or not currency.strip() or len(currency) > 12:
        raise ValueError("Explicit currency is required")
    out.update(serial=serial, kind=row["kind"], currency=currency.strip().upper(),
               price=decimal_price(row.get("price")), at=timestamp(row.get("at", row.get("observed"))))
    return out


def describe(rows, *, as_of, lookback_days=31, max_ask_age=2700, min_sample=3):
    """Use one latest observation per serial, separated by venue and currency.

    Asking prices and completed sales are never combined. Every reported median
    displays its sample size; expired and future-dated observations are rejected.
    """
    now = timestamp(as_of)
    if not (1 <= lookback_days <= 365 and 1 <= max_ask_age <= 86400 and min_sample >= 1):
        raise ValueError("Invalid time window or minimum sample")
    if not isinstance(rows, list):
        raise ValueError("Input must be an array of observations")
    latest = {"sale": {}, "ask": {}}
    rejected = []
    for index, input_row in enumerate(rows):
        try:
            row = normalize(input_row)
            age = now - row["at"]
            max_age = lookback_days * 86400 if row["kind"] == "sale" else max_ask_age
            if age < 0 or age > max_age:
                raise ValueError("Outside observation window")
            identity = (row["collection"], row["market"], row["currency"], row["serial"])
            old = latest[row["kind"]].get(identity)
            if old is None or row["at"] > old["at"]:
                latest[row["kind"]][identity] = row
        except ValueError as exc:
            rejected.append({"index": index, "reason": str(exc)})
    groups = defaultdict(lambda: {"sale": [], "ask": []})
    for kind, records in latest.items():
        for row in records.values():
            group = tuple(row[k] for k in FIELDS) + (row["currency"],)
            groups[group][kind].append(row["price"])

    results = []
    for key, group in sorted(groups.items()):
        sales, asks = group["sale"], group["ask"]
        result = dict(zip(FIELDS + ("currency",), key))
        result.update(
            sale_count=len(sales), ask_count=len(asks),
            sale_median=str(median(sales)) if len(sales) >= min_sample else None,
            lowest_ask=str(min(asks)) if asks else None,
        )
        results.append(result)
    return {
        "as_of": dt.datetime.fromtimestamp(now, dt.timezone.utc).isoformat(),
        "lookback_days": lookback_days, "max_ask_age_seconds": max_ask_age,
        "minimum_sale_sample": min_sample,
        "valid_unique_sales": len(latest["sale"]), "valid_unique_asks": len(latest["ask"]),
        "rejected": rejected, "groups": results,
        "notice": "Descriptive observations only, not quotes, executable orders or financial advice.",
    }
