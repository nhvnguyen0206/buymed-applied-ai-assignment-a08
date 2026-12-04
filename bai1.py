import argparse
import csv
import json
from pathlib import Path

USD_TO_VND = 24_800
SUPPORTED_CURRENCIES = {"VND", "USD"}

def process(orders_path):
    seen_ids = set()
    clean = []     # (order_id, customer_id, revenue_vnd)
    excluded = []  # (row, order_id, reason)

    with open(orders_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row_no, row in enumerate(reader, start=2):
            order_id = (row["order_id"] or "").strip()
            if not order_id:
                raise ValueError(f"dong {row_no}: order_id rong, de bai khong noi cach xu ly")

            # 1) Trung: giu dong dau tien cua moi order_id
            if order_id in seen_ids:
                excluded.append((row_no, order_id, "DUPLICATE"))
                continue
            seen_ids.add(order_id)

            # 2) Trang thai chi tinh Completed
            if (row["status"] or "").strip() != "COMPLETED":
                excluded.append((row_no, order_id, "STATUS"))
                continue

            # 3) Thieu so tien
            raw = (row["amount"] or "").strip()
            if raw == "":
                excluded.append((row_no, order_id, "MISSING_AMOUNT"))
                continue
            amount = int(raw)

            # 4) So am
            if amount < 0:
                excluded.append((row_no, order_id, "NEGATIVE_AMOUNT"))
                continue

            # 5) Tien te khong ho tro
            currency = (row["currency"] or "").strip()
            if currency not in SUPPORTED_CURRENCIES:
                excluded.append((row_no, order_id, "CURRENCY"))
                continue

            revenue_vnd = amount * USD_TO_VND if currency == "USD" else amount
            clean.append((order_id, (row["customer_id"] or "").strip(), revenue_vnd))

    return clean, excluded


def build_summary(clean):
    by_customer = {}
    for _, customer_id, revenue in clean:
        by_customer[customer_id] = by_customer.get(customer_id, 0) + revenue
    return {
        "valid_orders": len(clean),
        "revenue_vnd": sum(r for _, _, r in clean),
        "revenue_by_customer": dict(sorted(by_customer.items())),
    }


def write_outputs(clean, excluded, out_dir):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "clean.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["order_id", "customer_id", "revenue_vnd"])
        w.writerows(clean)
    with open(out / "excluded.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["row", "order_id", "reason"])
        w.writerows(excluded)
    summary = build_summary(clean)
    with open(out / "summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)
        f.write("\n")
    return summary


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--orders", default="data/orders.csv")
    ap.add_argument("--out", default=".")
    args = ap.parse_args()
    clean, excluded = process(args.orders)
    summary = write_outputs(clean, excluded, args.out)
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    print(f"clean={len(clean)} excluded={len(excluded)}")


if __name__ == "__main__":
    main()
