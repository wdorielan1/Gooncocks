#!/usr/bin/env python3
"""
Prints a sample recap using made-up data - no Yahoo account, no internet
connection, and no environment variables needed. Run this first to confirm
the recap format looks right before touching any real API credentials.
"""
import re

from awards import REGULAR_SEASON_WEEKS, generate_recap
from sample_data import SAMPLE_MATCHUPS
from awards import compute_awards
from discord_client import build_teaser
from webpage import render_html

if __name__ == "__main__":
    print(generate_recap(week=1, matchups=SAMPLE_MATCHUPS))

    # The Discord post: each award on its own lines, manager with team name.
    teaser = build_teaser(3, compute_awards(SAMPLE_MATCHUPS), page_url="https://example.com/recap.html")
    print("\n" + teaser)
    parts = teaser.split("\n\n")
    assert parts[0] == "🦚 **Gooncocks · Week 3 Recap**", parts
    assert parts[1].startswith("🏆 **Goon of the Week**\n") and parts[1].endswith(" pts · +$50"), parts
    assert parts[2].startswith("🐓 **Cock of the Week**\n") and parts[2].endswith(" pts"), parts
    assert parts[3] == "Full recap:\nhttps://example.com/recap.html", parts
    # Weekly money stops after the 14 regular-season weeks: playoffs are 15-17.
    awards = compute_awards(SAMPLE_MATCHUPS)
    for wk, paid in ((14, True), (15, False), (17, False)):
        assert ("$50" in build_teaser(wk, awards)) == paid, build_teaser(wk, awards)
        assert ("$50" in generate_recap(week=wk, matchups=SAMPLE_MATCHUPS)) == paid, wk
        assert ("$50" in render_html(wk, SAMPLE_MATCHUPS)) == paid, wk
    assert build_teaser(15, awards).split("\n\n")[1].endswith(" pts"), build_teaser(15, awards)

    # The pot adds up: buy-ins = weekly Goon money + 1st + 2nd, everywhere it's shown.
    rules = open("manager-career-center/data/payouts.js", encoding="utf-8").read()
    y = {k: int(v) for k, v in re.findall(r"(\w+): (\d+)", re.search(r"2026: \{(.*?)\}", rules).group(1))}
    assert 10 * y["buyIn"] == REGULAR_SEASON_WEEKS * y["goonWeekly"] + y["first"] + y["second"] + y["third"], y
    pot = open("landing.html", encoding="utf-8").read().split('id="money"')[1].split("</section>")[0]
    assert re.findall(r'class="amt[^"]*">\$([\d,]+)<', pot) == [str(y["buyIn"]), f"{y['first']:,}", str(y["second"]), str(y["goonWeekly"])], pot

    odd = {"goon": {"team": "*Goon_Squad*", "manager": "Will", "score": 150.0},
           "cock": {"team": "Bench", "manager": None, "score": 60.5}}
    assert "**Will** (*\\*Goon\\_Squad\\**)" in build_teaser(1, odd), build_teaser(1, odd)
    assert "🐓 **Cock of the Week**\n**Bench**\n60.50 pts" in build_teaser(1, odd), build_teaser(1, odd)
    print("\nDiscord teaser checks passed.")
