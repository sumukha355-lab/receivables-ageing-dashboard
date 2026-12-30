"""Offline showcase using fictional inputs. Run with Python 3.11 or later."""
import csv
from pathlib import Path
import datetime as dt
import re

ACTIVE = ("Unpaid", "Overdue", "Partially Paid")

def to_float(v):
    if v is None or v == "":
        return None
    if isinstance(v, (int, float)):
        return float(v)
    s = str(v).strip()
    neg = (s.startswith("(") and s.endswith(")")) or s.startswith("-")
    s = re.sub(r"[^\d.]", "", s)
    try:
        x = float(s)
    except ValueError:
        return None
    return -x if neg else x

def parse_date(v):
    if v is None or v == "":
        return None
    if isinstance(v, dt.datetime):
        return v.date()
    if isinstance(v, dt.date):
        return v
    s = re.sub(r"(?i)(?<=\d)(st|nd|rd|th)\b", "", str(v).strip())
    s = re.sub(r"(?i)sept", "Sep", s)
    s = re.sub(r"[,\s/\.]+", "-", s).strip("-")
    for f in ("%d-%m-%Y", "%d-%b-%Y", "%d-%B-%Y", "%d-%m-%y", "%d-%b-%y", "%Y-%m-%d"):  # day first (India)
        try:
            return dt.datetime.strptime(s, f).date()
        except ValueError:
            pass
    return None

def month_sort_key(s):
    try:
        return dt.datetime.strptime(s, "%b-%Y")
    except ValueError:
        return dt.datetime.max

def recalc(rec, today=None):
    """Recompute Outstanding Amount and Invoice Status. Manual statuses are respected."""
    today = today or dt.date.today()
    amt = to_float(rec.get("Amount")) or 0.0
    paid = to_float(rec.get("Paid Amount")) or 0.0
    st = rec.get("Invoice Status") or ""
    if st in ("Credit Note", "Non-Payable"):
        rec["Outstanding Amount"] = 0.0
    elif st == "Bad Debt":
        rec["Outstanding Amount"] = round(max(amt - paid, 0.0), 2)   # kept, so write-off value stays visible
    else:
        out = round(max(amt - paid, 0.0), 2)
        rec["Outstanding Amount"] = out
        if amt > 0 and out <= 0.005:
            rec["Invoice Status"], rec["Outstanding Amount"] = "Paid", 0.0
        elif paid > 0:
            rec["Invoice Status"] = "Partially Paid"
        else:
            due = parse_date(rec.get("Due Date"))
            rec["Invoice Status"] = "Overdue" if due and due < today else "Unpaid"
    rec["Paid Amount"] = round(paid, 2)
    return rec

def summarise(records, today=None):
    """Totals for ONE currency's records (never mix currencies)."""
    today = today or dt.date.today()
    s = {"count": len(records), "invoiced": 0.0, "received": 0.0, "outstanding": 0.0, "overdue": 0.0,
         "bad_debt": 0.0, "by_status": {}, "monthly": {}, "clients": {},
         "ageing": {"Not due": 0.0, "1-30": 0.0, "31-60": 0.0, "61-90": 0.0, "90+": 0.0}}
    for r in records:
        amt, paid, out, st = r["Amount"] or 0, r["Paid Amount"] or 0, r["Outstanding Amount"] or 0, r["Invoice Status"]
        bs = s["by_status"].setdefault(st, {"count": 0, "amount": 0.0})
        bs["count"] += 1
        bs["amount"] += amt
        if st in ("Credit Note", "Non-Payable"):
            continue
        s["invoiced"] += amt
        s["received"] += paid
        m = s["monthly"].setdefault(r["Invoice Month"] or "?", {"invoiced": 0.0, "received": 0.0})
        m["invoiced"] += amt
        m["received"] += paid
        if st == "Bad Debt":
            s["bad_debt"] += out
        elif st in ACTIVE:
            s["outstanding"] += out
            s["clients"][r["Client Name"]] = s["clients"].get(r["Client Name"], 0.0) + out
            due = r["Due Date"] if isinstance(r["Due Date"], dt.date) else None
            days = (today - due).days if due else 0
            if due and days > 0:
                s["overdue"] += out
            b = "Not due" if days <= 0 else "1-30" if days <= 30 else "31-60" if days <= 60 else "61-90" if days <= 90 else "90+"
            s["ageing"][b] += out
    s["monthly"] = dict(sorted(s["monthly"].items(), key=lambda kv: month_sort_key(kv[0])))
    return s

def demo():
    with Path(__file__).with_name("sample.csv").open(encoding="utf8", newline="") as source:
        rows = list(csv.DictReader(source))

    today = dt.date(2026, 3, 31)
    records = []
    for r in rows:
        record = {"Client Name": r["reference"], "Invoice Month": r["month"],
                  "Amount": int(r["amount"]), "Paid Amount": int(r["received"]),
                  "Due Date": dt.date.fromisoformat(r["due"])}
        records.append(recalc(record, today))
    totals = summarise(records, today)
    print("Invoice|Status|Received|Open INR")
    for r in records:
        print(f'{r["Client Name"]}|{r["Invoice Status"]}|{r["Paid Amount"]:,.0f}|{r["Outstanding Amount"]:,.0f}')
    print(f'Total open|{totals["outstanding"]:,.0f}|Past due|{totals["overdue"]:,.0f}')
    for bucket, value in totals["ageing"].items():
        print(f'Age in days|{bucket}|Open INR|{value:,.0f}')


if __name__ == "__main__":
    demo()
