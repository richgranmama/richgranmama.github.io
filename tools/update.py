#!/usr/bin/env python3
"""인스타·쓰레드에 올라간 카드를 배경화면(아이폰·갤럭시)으로 만들어 사이트에 추가합니다.

올라간 카드 기록(posted_log.json, threads_log.json)과 문장(sayings.csv)을
자동 게시 저장소에서 읽어 와서, 아직 없는 번호만 새로 만듭니다.
결과: iphone/NNN.png, galaxy/NNN.png, list.json (사이트가 랜덤으로 뽑을 번호 목록)
"""
import csv
import io
import json
import urllib.request
from pathlib import Path

from make_wallpaper import wallpaper

SITE = Path(__file__).resolve().parent.parent
SRC = "https://raw.githubusercontent.com/parkhyemee0-stack/granmama-autopost/main/"


def get(name):
    with urllib.request.urlopen(SRC + name, timeout=30) as r:
        return r.read().decode("utf-8")


def main():
    posted = set()
    for log in ("posted_log.json", "threads_log.json"):
        for e in json.loads(get(log)):
            stem = e["file"].split(".")[0]
            if stem.isdigit():
                posted.add(int(stem))
    rows = {int(r["no"]): r["text"] for r in csv.DictReader(io.StringIO(get("sayings.csv"))) if r["no"].strip().isdigit()}
    have = {int(p.stem) for p in (SITE / "iphone").glob("*.png") if p.stem.isdigit()}
    new = sorted(n for n in posted - have if n in rows)
    for n in new:
        lines = [s.strip() for s in rows[n].split("|")]
        wallpaper(lines, SITE / "iphone" / f"{n:03d}.png", (1179, 2556))
        wallpaper(lines, SITE / "galaxy" / f"{n:03d}.png", (1080, 2340))
        print(f"{n:03d} 배경화면 추가")
    nums = sorted(int(p.stem) for p in (SITE / "iphone").glob("*.png")
                  if p.stem.isdigit() and (SITE / "galaxy" / p.name).exists())
    (SITE / "list.json").write_text(json.dumps(nums) + "\n")
    print(f"모두 {len(nums)}장 (새로 {len(new)}장)")


if __name__ == "__main__":
    main()
