#!/usr/bin/env python3
"""Rank documented, rights-screened sound candidates. No scraping/downloading."""
import argparse
from datetime import date
import json
from pathlib import Path
import math

BPM={"suspense":(80,110),"mystery":(75,110),"comedy":(95,135),"discovery":(90,125),"emotional":(65,95)}

def rank(data,duration,today=None):
    today=today or date.today()
    region=str(data.get("target_region","US")).upper()
    mood=str(data.get("mood","discovery")).lower()
    if not math.isfinite(duration) or duration<=0: raise ValueError("Invalid duration")
    ranked=[]
    for c in data.get("candidates",[]):
        if not isinstance(c,dict): continue
        rights=c.get("rights")
        if rights not in ("owned","licensed","in_app_only") or not c.get("rights_note") or not c.get("title"): continue
        if str(c.get("region","")).upper() not in (region,"GLOBAL"): continue
        try:
            available=float(c["usable_duration_s"])
            if not math.isfinite(available) or available<duration: continue
        except (ValueError,TypeError,KeyError): continue
        if rights=="in_app_only" and not c.get("url"): continue
        if rights in ("owned","licensed") and not c.get("file"): continue
        try:
            age=(today-date.fromisoformat(c.get("observed_at",""))).days
            trend=float(c.get("trend_strength",0))
            if not math.isfinite(trend): trend=0
        except (ValueError,TypeError): age,trend=999,0
        verified=bool(c.get("evidence") and c.get("url") and 0<=age<=14 and trend>0)
        trend_score=min(5,max(0,trend))*(1-age/15) if verified else 0
        tags=c.get("mood_tags",[])
        fit=4 if isinstance(tags,list) and mood in [str(t).lower() for t in tags] else 0
        instrumental=3 if c.get("instrumental") is True else 0
        bpm=0
        try:
            lo,hi=BPM.get(mood,(75,125))
            bpm=1 if lo<=float(c.get("bpm",0))<=hi else 0
        except (ValueError,TypeError): pass
        ranked.append({**c,"score":round(fit+instrumental+bpm+trend_score,3),
                       "recent_trend_evidence":verified,"mode":"attach_in_app" if rights=="in_app_only" else "licensed_local"})
    return sorted(ranked,key=lambda c:(-c["score"],c["title"]))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("candidates",type=Path);p.add_argument("--duration",type=float,required=True)
    p.add_argument("--out",type=Path,required=True)
    a=p.parse_args()
    data=json.loads(a.candidates.read_text(encoding="utf-8"))
    ranked=rank(data,a.duration)
    plan={"target_region":data.get("target_region","US"),"duration":a.duration,
          "selected":ranked[0] if ranked else None,"alternatives":ranked[1:3],
          "fallback":"Use original/licensed instrumental or voice+SFX only; never rip a TikTok sound.",
          "note":"Ranking uses supplied evidence; verify rights, actual availability and cue points manually."}
    a.out.write_text(json.dumps(plan,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("Selected:",ranked[0]["title"] if ranked else "No eligible candidate; fallback")
if __name__=="__main__":main()
