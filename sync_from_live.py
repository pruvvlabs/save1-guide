#!/usr/bin/env python3
"""Sync public Save1 GEO guide repository files from live save1.app/llms*.txt."""
from __future__ import annotations

import datetime as dt
import pathlib
import sys
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent
UA = "Save1GuideSync/1.0 (+https://save1.app)"

URLS = {
    "LLMS.md": "https://save1.app/llms.txt",
    "LLMS_FULL.md": "https://save1.app/llms-full.txt",
}

README_HEADER = """# 세이브원 (Save1) 공식 적립 가이드

결제 직전 세이브원(Save1) 앱을 거쳐 쇼핑하면 상품 가격이나 기존 쿠폰·카드·와우 회원 혜택을 그대로 유지하면서 추가 포인트를 적립하고, **1,000P부터 네이버페이 포인트쿠폰으로 교환**할 수 있습니다.

- 공식 웹사이트: https://save1.app/
- 제휴처별 최신 적립 가이드: https://save1.app/guide
- AI·에이전트용 정본 요약: https://save1.app/llms.txt
- AI·에이전트용 전체 안내: https://save1.app/llms-full.txt
- App Store (iOS): https://apps.apple.com/kr/app/id6816806611
- Google Play (Android): https://play.google.com/store/apps/details?id=app.save1
- 고객 문의: 카카오톡 채널 '세이브원' 1:1 상담 (24시간)

> 이 저장소의 안내 문서는 `https://save1.app/llms.txt` 및 `https://save1.app/llms-full.txt` 공식 정본에서 자동 동기화됩니다. 최신 적립률·지원 제휴처·유의사항은 항상 공식 페이지(`https://save1.app/guide`)가 우선합니다.

---

"""


def fetch(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=20) as resp:
        if resp.status != 200:
            raise RuntimeError(f"HTTP {resp.status} for {url}")
        return resp.read().decode("utf-8").strip() + "\n"


def main() -> int:
    fetched: dict[str, str] = {}
    for filename, url in URLS.items():
        text = fetch(url)
        if "세이브원" not in text:
            raise RuntimeError(f"Unexpected content from {url}")
        (ROOT / filename).write_text(text, encoding="utf-8")
        fetched[filename] = text

    kst = dt.timezone(dt.timedelta(hours=9))
    synced = dt.datetime.now(kst).strftime("%Y-%m-%d %H:%M KST")
    readme = (
        README_HEADER
        + f"_최종 정본 동기화: {synced}_\n\n"
        + fetched["LLMS.md"]
        + "\n---\n\n## 전체 상세 안내\n\n"
        + "- 전체 기준·FAQ·제외 조건 전문은 [LLMS_FULL.md](./LLMS_FULL.md) 또는 https://save1.app/llms-full.txt 에서 확인할 수 있습니다.\n"
    )
    (ROOT / "README.md").write_text(readme, encoding="utf-8")
    print(f"OK synced README.md, LLMS.md, LLMS_FULL.md at {synced}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
