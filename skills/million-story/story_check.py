#!/usr/bin/env python3
"""Editorial structure lint. Not a fact checker or a view predictor."""
import argparse
import json
from pathlib import Path
import re
from urllib.parse import urlparse

KINDS={"true","legend","what-if"}
TYPES={"hook","setup","escalation","discovery","payoff"}
FIELDS=("title","language","hook","question","protagonist","goal","stakes","payoff","final_line")

def nonempty(x):
    return isinstance(x,str) and bool(x.strip())

def check(data):
    errors,warnings=[],[]
    if not isinstance(data,dict):
        return ["Story must be an object"],[]
    for key in FIELDS:
        if not nonempty(data.get(key)): errors.append(f"Missing {key}")
    kind=data.get("kind")
    if kind not in KINDS: errors.append("Invalid story kind")
    sources=data.get("source_urls",[])
    if not isinstance(sources,list):
        errors.append("source_urls must be a list"); sources=[]
    valid=set()
    for url in sources:
        if not isinstance(url,str) or urlparse(url).scheme not in {"https","http"} or not urlparse(url).netloc:
            errors.append("Invalid source URL")
        else: valid.add(url)
    if kind=="true" and not valid: errors.append("True story requires sources")
    elif kind=="true" and len(valid)<2: warnings.append("Corroborate or qualify surprising claims")
    if kind in {"legend","what-if"} and not nonempty(data.get("disclosure")):
        errors.append("Require an explicit narrated or on-screen disclosure")
    hook=data.get("hook","")
    if nonempty(hook):
        if len(hook.split())>12: warnings.append("Long hook: check actual first-three-second timing")
        if re.match(r"^(did you know|imagine|this is insane|знаете ли вы|представьте)\b",hook.strip(),re.I):
            warnings.append("Generic opening: start with a concrete action")
    beats=data.get("beats",[])
    if not isinstance(beats,list) or len(beats)<6 or not all(isinstance(x,dict) for x in beats):
        return errors+["At least six beat objects required"],warnings
    if beats[0].get("type")!="hook" or beats[-1].get("type")!="payoff":
        errors.append("First beat must be hook and last beat payoff")
    if sum(x.get("type")=="escalation" for x in beats)<2: errors.append("Need two escalations")
    if not {"setup","discovery"}.issubset({str(x.get("type")) for x in beats}):
        errors.append("Missing setup or discovery")
    ids=set(); narrations=set(); consequences=set()
    for i,beat in enumerate(beats):
        name=beat.get("id")
        if not nonempty(name) or name in ids: errors.append(f"Beat {i+1}: missing or duplicate id")
        else: ids.add(name)
        if beat.get("type") not in TYPES: errors.append(f"Beat {i+1}: invalid type")
        for field in ("narration","cause","consequence","visual"):
            if not nonempty(beat.get(field)): errors.append(f"Beat {i+1}: missing {field}")
        for field,seen in (("narration",narrations),("consequence",consequences)):
            value=beat.get(field)
            if nonempty(value):
                key=" ".join(value.casefold().split())
                if key in seen: warnings.append(f"Beat {i+1}: repeated {field}; review filler")
                seen.add(key)
        claims=beat.get("claims")
        if not isinstance(claims,list) or not all(nonempty(x) for x in claims):
            errors.append(f"Beat {i+1}: claims must be an array of claim IDs")
        elif kind=="true" and not claims:
            warnings.append(f"Beat {i+1}: no claim IDs; check factual assertions")
    if beats[0].get("narration")!=hook: warnings.append("First beat differs from hook")
    if beats[-1].get("narration")!=data.get("final_line"): warnings.append("Last beat differs from final line")
    return errors,warnings

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("story",type=Path)
    args=parser.parse_args()
    try:
        errors,warnings=check(json.loads(args.story.read_text(encoding="utf-8")))
    except (OSError,ValueError,TypeError) as e:
        parser.exit(1,f"ERROR: {e}\n")
    for w in warnings: print("WARN:",w)
    for e in errors: print("ERROR:",e)
    if errors: raise SystemExit(1)
    print("Story structure OK. Manually check facts, causality, payoff and speech timing.")

if __name__=="__main__":
    main()
