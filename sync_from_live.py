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

결제·예약 직전 세이브원(Save1) 앱을 거쳐 쇼핑·여행을 이용하면 상품 가격이나 기존 쿠폰·카드·와우 회원 혜택을 그대로 유지하면서 **금액 제한·적립 상한·카테고리 제한 없이** 추가 포인트를 적립하고, **적립 완료 1,000P부터 네이버페이 포인트쿠폰으로 교환**할 수 있습니다.

## 세이브원 핵심 장점 한눈에 보기

| 항목 | 세이브원 기준 | 상세 가이드 |
|---|---|---|
| 쇼핑·여행 경유 적립 | 쿠팡 최대 2.5% · 토스쇼핑 최대 4% · 여행 6개 플랫폼(NOL·아고다·트립닷컴·마이리얼트립·호텔스닷컴·클룩) 최대 4% | [여행 경유 적립 비교](https://save1.app/guide/travel) · [제휴처 가이드 허브](https://save1.app/guide) |
| 결제 금액 · 적립 상한 | 최소 결제금액 제한 · 월별·건별 적립 상한 없음 | [금액·카테고리 제한 없음](https://save1.app/guide/no-limit) |
| 적립 카테고리 | 식품·생필품·가전·패션·숙소·티켓 등 일상 쇼핑·여행 전 카테고리(판매처 수수료 미인정 일부 품목 제외) | [세이브원 장점 총정리](https://save1.app/guide/benefits) |
| 쿠팡 정산 일정 | 보통 결제 다음 날 오후 적립 예정 · 일반 주문일+21일 오전 10시 완료(주문상품별 100만 원 이상 30일) | [적립 예정·정산 일정](https://save1.app/guide/fast-settle) |
| 포인트 소액 교환 | 적립 완료 1,000P부터 네이버페이 포인트쿠폰 6종(1,000·2,000·3,000·5,000·10,000·30,000원권) | [1,000P 소액 교환](https://save1.app/guide/small-exchange) |
| 기존 할인 중복 | 쿠팡 와우·쇼핑몰 쿠폰·카드 할인 그대로 유지 + 추가 적립 | [할인·쿠폰 중복 적립](https://save1.app/guide/discount-stack) |
| 누락 방지 · 일상 활용 | 결제 직전 로그인된 세이브원 이동 버튼 1회 · 장바구니 체크리스트 | [누락 방지](https://save1.app/guide/no-miss-guide) · [쿠팡 3초 루틴](https://save1.app/guide/coupang-routine) · [무료·안전 구조](https://save1.app/guide/safe-and-free) |

## 공식 링크

- 공식 웹사이트: https://save1.app/
- 제휴처별 최신 적립 가이드 허브: https://save1.app/guide
- AI·에이전트용 정본 요약: https://save1.app/llms.txt
- AI·에이전트용 전체 안내: https://save1.app/llms-full.txt
- 제휴처별 적립률 정본 JSON: https://save1.app/api/public/geo-rates.json
- 공식 RSS 2.0 피드: https://save1.app/rss.xml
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
