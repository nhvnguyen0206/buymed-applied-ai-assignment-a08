import argparse
import json
import sys

MAX_VALUE = 1_000_000_000
DISCOUNT_THRESHOLD = 560_000        # giam khi eligible > 560,000
DISCOUNT_PERCENT = 11
DISCOUNT_CAP = 105_000
FREE_SHIP_THRESHOLD = 1_140_000     # mien phi ship khi subtotal >= 1,140,000


def is_valid_number(value):
    return type(value) is int and 0 <= value <= MAX_VALUE


def solve(item):
    # Moi phan tu: tra ve ket qua hoac loi INVALID_INPUT, khong lam dung ca mang
    if not isinstance(item, dict):
        return {"id": None, "error": "INVALID_INPUT"}

    item_id = item.get("id")
    subtotal = item.get("subtotal")
    shipping = item.get("shipping")
    eligible = item.get("eligible")   

    if not is_valid_number(subtotal) or not is_valid_number(shipping) or not is_valid_number(eligible):
        return {"id": item_id, "error": "INVALID_INPUT"}

    if eligible > subtotal:
        return {"id": item_id, "error": "INVALID_INPUT"}

    if eligible > DISCOUNT_THRESHOLD:
        automatic_discount = min(eligible * DISCOUNT_PERCENT // 100, DISCOUNT_CAP)
    else:
        automatic_discount = 0

    voucher_discount = 0

    if subtotal >= FREE_SHIP_THRESHOLD:
        shipping = 0

    total = subtotal - automatic_discount - voucher_discount + shipping

    return {
        "id": item_id,
        "automatic_discount": automatic_discount,
        "voucher_discount": voucher_discount,
        "shipping": shipping,
        "total": total,
    }


def main():
    ap = argparse.ArgumentParser(description="Bai 3 (v2): tinh thanh toan co eligible")
    ap.add_argument("input", nargs="?", help="file JSON dau vao; bo trong de doc stdin")
    args = ap.parse_args()

    if args.input:
        with open(args.input, encoding="utf-8") as f:
            items = json.load(f)
    else:
        items = json.load(sys.stdin)

    results = [solve(item) for item in items]
    print(json.dumps(results, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()