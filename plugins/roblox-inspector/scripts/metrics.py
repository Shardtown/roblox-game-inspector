#!/usr/bin/env python3
"""Local statistical utilities. No attribution inference or external calls."""
import argparse
import csv
import json
import math
from decimal import Decimal, InvalidOperation

def rate(successes, eligible):
    if not isinstance(successes,int) or not isinstance(eligible,int) or eligible<=0 or not 0<=successes<=eligible:
        raise ValueError("Expected integer count: 0 <= successes <= eligible, eligible > 0")
    p=successes/eligible
    z=1.959963984540054
    den=1+z*z/eligible
    center=(p+z*z/(2*eligible))/den
    half=z*math.sqrt(p*(1-p)/eligible+z*z/(4*eligible*eligible))/den
    return {"successes":successes,"eligible":eligible,"percent":round(100*p,3),
            "wilson_95_percent":[round(100*max(0,center-half),3),round(100*min(1,center+half),3)],
            "warning":"Small sample: exploratory" if eligible<100 else "Sampling interval only; attribution, selection and measurement error not included."}

def funnel(rows):
    if not rows:
        raise ValueError("Provide at least one funnel step")
    base=int(rows[0]["count"])
    prev=base
    if base<=0:
        raise ValueError("First count must be positive")
    result=[]
    for r in rows:
        n=int(r["count"])
        if not 0<=n<=prev:
            raise ValueError("Funnel counts must be non-increasing within one eligible, sequential cohort. Check instrumentation/deduplication.")
        result.append({"step":r["step"],"count":n,"percent_of_start":round(100*n/base,3),
                       "not_reached_from_prior":prev-n,"percent_reaching_from_prior":round(100*n/prev,3) if prev else None})
        prev=n
    return {"rows":result,"caveat":"Noncompletion is not an exact exit timestamp. Use one cohort, same time window and sequential unique-player counts."}

def acquisition(spend,count,unit,denominator):
    try:
        s=Decimal(spend)
    except InvalidOperation as e:
        raise ValueError("Invalid spend") from e
    if not s.is_finite() or s<0 or count<=0 or not unit.strip() or not denominator.strip():
        raise ValueError("Finite non-negative spend, positive count, currency and denominator required")
    return {"spend":str(s),"count":count,"currency":unit,"denominator":denominator,
            "cost_per":str((s/Decimal(count)).quantize(Decimal("0.000001"))),
            "caveat":"Valid only if numerator and denominator share attribution window/cohort and currency."}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="command",required=True)
    a=sub.add_parser("rate");a.add_argument("successes",type=int);a.add_argument("eligible",type=int)
    a=sub.add_parser("funnel");a.add_argument("csv",help="CSV with step,count, one sequential cohort")
    a=sub.add_parser("cost");a.add_argument("spend");a.add_argument("count",type=int);a.add_argument("--currency",required=True);a.add_argument("--denominator",required=True)
    a=p.parse_args()
    try:
        if a.command=="rate": d=rate(a.successes,a.eligible)
        elif a.command=="funnel":
            with open(a.csv,encoding="utf-8-sig",newline="") as f:d=funnel(list(csv.DictReader(f)))
        else: d=acquisition(a.spend,a.count,a.currency,a.denominator)
        print(json.dumps(d,ensure_ascii=False,indent=2))
    except (ValueError,KeyError,OSError) as exc: p.exit(2,f"Error: {exc}\n")

if __name__=="__main__": main()
