# Receivables ageing dashboard

Python · Accounts receivable · MIS reporting

Which invoices need collection follow-up when customers have already made partial payments?

**[Open interactive demo](https://sumukha355-lab.github.io/receivables-ageing-dashboard/)** · Fictional data · No installation required

Adjust the first receipt to see how a partial payment affects the collection list on 31 March 2026. Use Reset to restore the starting values.

INR • JavaScript demo of Python ageing rules.

![Screenshot of the interactive example](screenshot.png)

## Sample output

![INR 17,000 open · INR 13,200 past due](report.svg)

## Approach

Calculate each remaining balance and group it by days past due as of 31 March 2026. Keep payment status separate from ageing so a partially paid invoice can still be overdue.

- Recalculate paid, partially paid, overdue and unpaid statuses.
- Separate amounts due later from four past-due bands.
- Summarise a single currency without mixing customer records or exchange rates.

## What a reviewer can do

DEMO-01 has INR 6,000 left after a partial receipt. It contributes to the 1–30 day bucket. Of INR 17,000 open, INR 3,800 is not yet due. The collections team can focus on the remaining INR 13,200.

## Run the demonstration

Download the repository ZIP, extract it and open a terminal in the folder containing [demo.py](demo.py) and [sample.csv](sample.csv). Run with Python 3.11 or later. No package installation or network connection is required.

```sh
python demo.py
```

The script prints a table. The preview is a static rendering of the supplied sample run. Edits to the CSV affect terminal output only. Keep the original headers.

## Try a change

Change the receipt for DEMO-01 from 4000 to 10000. Open balances should fall to INR 11,000 and past-due balances to INR 7,200. Use whole INR amounts.

## Scope

This is a focused extract of a larger local application. All examples are fictional. The figures illustrate the logic and do not represent employer results or measured business impact.
