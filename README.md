# Rubi Workshop Promotion

https://promotion.rubiworkshop.com 루비워크샵에서 지금 진행 중인 프로모션을 배너 형태로 위에서 아래로 보여 주는 페이지입니다.

- 톤: bike.rubiworkshop.com과 같은 서체(영문 Pretendard, 한글 에스코어 드림 4, 굵기 400 하나), 회색 플레이트, 가는 선, 화살표가 붙은 외곽선 버튼.
- 배너: 회색 카드 한 장에 왼쪽 글, 오른쪽 사진(모바일은 사진이 위). 번호와 라벨, 남은 기간 칩, 제목(영문 + 한글), 큰 혜택 숫자, 대상·혜택·기간 표, 버튼, 유의사항.
- 정적 사이트, 빌드 결과물을 그대로 배포합니다. 한국어 본문은 HTML에 들어 있어 자바스크립트 없이도 읽힙니다.

## 구조

```
index.html             메인 (빌드 결과물, 직접 고치지 않음)
data/promotions.json   프로모션 원본 (사이트 문구, 프로모션 목록)
tools/build.py         JSON으로 index.html, sitemap.xml을 다시 만듦
assets/site.css        스타일
assets/site.js         남은 기간 칩(D-n), 마감 지난 배너 숨김, GA4 이벤트
images/                배너 사진, og.jpg
404.html, CNAME, robots.txt, sitemap.xml
```

## 프로모션 추가, 수정, 내리기

`data/promotions.json`의 `promotions` 배열만 고치고 `python3 tools/build.py`를 실행합니다. (`--check`는 반영 여부만 확인) 배열 순서가 화면 위에서 아래 순서입니다.

| 키 | 내용 |
|---|---|
| `id` | 주소 앵커이자 GA 이벤트 값 (`#my-quoc-2026`) |
| `active` | false면 페이지에서 빠짐 |
| `summary` | 상단 목록에 보이는 한 줄 |
| `label`, `title`, `titleKo` | 배너 라벨, 영문 제목, 한글 부제 |
| `benefit` | 큰 숫자(`value`), 단위(`unit`), 아래 설명(`label`) |
| `desc` | 소개 문단 |
| `meta` | [항목, 내용] 목록 (대상, 혜택, 기간 등) |
| `start`, `end` | YYYY-MM-DD, 한국 시간 기준. `end`가 있으면 칩에 D-n이 붙고, 지나면 빌드에서 빠지고 빌드 전이라도 화면에서 숨겨집니다. 없으면 "상시 진행" |
| `image` | `src`, `alt`, `w`, `h`, `pos`(object-position) |
| `actions` | 버튼 목록, `solid: true`가 검은 버튼 |
| `terms` | 유의사항 (접힘) |

모든 프로모션이 끝나면 "지금은 진행 중인 프로모션이 없습니다" 안내가 나옵니다.

## 검색 최적화

대표 주소(canonical), 설명, Open Graph·트위터 카드, 구조화 데이터(WebPage + ItemList + BicycleStore), 이미지 alt, sitemap.xml, robots.txt가 들어 있습니다. 네이버 서치어드바이저, 구글 서치 콘솔 소유 확인 메타 태그는 `tools/build.py` 머리의 안내 주석 자리에 붙인 뒤 다시 빌드합니다.

## 구글 애널리틱스 (GA4)

bike.rubiworkshop.com과 같은 측정 ID(`G-JL1KFMCJLL`), content_group `promotion`. 이벤트는 `promo_click`(promo, label), `promo_view`(promo).

## 배포

Cloudflare Pages(또는 GitHub Pages)에 이 저장소를 연결하고 빌드 명령 없이 루트 폴더를 그대로 배포합니다. 도메인은 `promotion.rubiworkshop.com`(`CNAME`), DNS에 CNAME 레코드를 추가합니다.
