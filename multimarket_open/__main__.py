"""Command line toolkit. Inputs are saved local snapshots; no network access."""
import argparse
import json
from pathlib import Path
import sys
import time

from .analysis import describe, timestamp
from .core import frag_rows, parse, bubble_traits, yg_traits


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    stats = sub.add_parser("analyze", help="Summarize normalized JSON observations")
    stats.add_argument("input", type=Path)
    stats.add_argument("--as-of", help="Timezone-aware ISO-8601 timestamp; default: now")
    stats.add_argument("--days", type=int, default=31)
    stats.add_argument("--max-ask-age", type=int, default=2700)
    stats.add_argument("--min-sample", type=int, default=3)
    fragment = sub.add_parser("parse-fragment", help="Parse a saved Fragment HTML list")
    fragment.add_argument("input", type=Path)
    fragment.add_argument("--collection", required=True)
    fragment.add_argument("--sold", action="store_true")
    fragment.add_argument("--as-of", help="Timezone-aware snapshot timestamp; default: now")
    bubble = sub.add_parser("parse-bubble-rarity", help="Parse a saved Bubble rarity table")
    bubble.add_argument("input", type=Path)
    yg = sub.add_parser("parse-ygift-rarity", help="Parse a saved YGift rarity JSON snapshot")
    yg.add_argument("input", type=Path)
    yg.add_argument("--collection", required=True)
    args = parser.parse_args()
    try:
        raw = args.input.read_text(encoding="utf-8-sig")
        as_of = getattr(args, "as_of", None)
        now = timestamp(as_of) if as_of else int(time.time())
        if args.command == "analyze":
            result = describe(json.loads(raw), as_of=now, lookback_days=args.days,
                              max_ask_age=args.max_ask_age, min_sample=args.min_sample)
        elif args.command == "parse-fragment":
            extracted = frag_rows(raw, args.collection, args.sold, now)
            if args.sold:
                result = [dict(x, serial=x["n"], collection=args.collection, kind="sale",
                               currency="TON") for x in extracted]
            else:
                result = [dict(x, serial=x["n"], collection=args.collection, kind="ask",
                               currency="TON", at=x["observed"]) for x in extracted]
        elif args.command == "parse-bubble-rarity":
            result = bubble_traits(parse(raw))
        else:
            result = yg_traits(json.loads(raw), args.collection)
        print(json.dumps(result, indent=2, ensure_ascii=False, default=str))
        return 0
    except (OSError, ValueError, TypeError, KeyError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
