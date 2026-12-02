# -*- coding: utf-8 -*-
# ---------------------------------------------------------------
# 전면광고 슬롯(adSlotBox)과 커뮤니티 안내문(setupPanel)에서
# 개발용 안내 문구를 뺄었습니다 (2026-09-18).
# 애드센스 승인 후 전면광고를 다시 켜려면:
#   1) 아래 <div class="ad-slot-box" id="adSlotBox"> 안에 실제 광고 코드를 넣고
#   2) assets/config.js 의 AD_INTERSTITIAL_ENABLED 를 true 로 바꿔준 뒤
#   3) python build_site.py 를 다시 실행해 전체 페이지를 갱신합니다.
# ---------------------------------------------------------------
"""Land Master Pro 사이트 빌더.
content_stage12.py / content_stage345.py 의 데이터로 site/ 안의 HTML을 생성한다.
콘텐츠를 고친 뒤 `python build_site.py` 를 다시 실행하면 된다."""
import html
import json
import os
from datetime import date

from content_stage12 import STAGE1, STAGE2
from content_stage345 import STAGE3, STAGE4, STAGE5
from content_facts import FACTS, DIFFICULTY_COLOR
from content_cases import CASES, slugify_check as cases_slugify_check
from content_glossary import GLOSSARY, GROUPS, slugify_check
from content_terms import TERMS as TERMS_1
from content_terms2 import TERMS2 as TERMS_2
from content_guides import GUIDES, guides_check, term_href_map
from site_contact import CONTACT_EMAIL

# 1차(2026-10-13) 10개 + 2차(2026-10-14) 8개. 스키마 동일.
TERMS = TERMS_1 + TERMS_2
TERM_DATA = {t["slug"]: t for t in TERMS}
# 2026-11-14: 용어 상세 개별 페이지(glossary-<slug>.html)를 폐기하고
# 주제별 심층 가이드(guide-<slug>.html)의 앵커로 통합했다. 사유는 content_guides.py 참고.
TERM_PAGES = term_href_map()
# 그룹키 → 그 주제의 심층 가이드 (용어사전·스테이지에서 링크)
GUIDE_BY_GROUP = {g["group"]: g for g in GUIDES}
# 법령 원문을 대조한 날짜 (묶음별로 다름) — 본문 하단 출처 주석에 쓴다
TERM_VERIFIED = dict([(t["slug"], "2026-10-13") for t in TERMS_1]
                     + [(t["slug"], "2026-10-14") for t in TERMS_2])

STAGES = [STAGE1, STAGE2, STAGE3, STAGE4, STAGE5]
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "site")
SITE_URL = os.environ.get("SITE_URL", "https://ttangstudy.com").rstrip("/")
# 2026-11-14: 같은 사이트를 ttangstudy.com(검색·애드센스 심사 트랙)과
# land.free336.com(광고 게재·유입 테스트 트랙) 두 곳에 올리는 투트랙 구성이다.
# 두 도메인이 각자 자기 쪽으로 canonical을 걸면 구글에는 전면 중복으로 보이므로,
# canonical은 어느 빌드에서든 CANONICAL_URL로 고정한다.
#
# 2026-12-02 투트랙 폐기. 실측: land.free336.com 구글 색인 0쪽
# (site: 검색 0건, GSC 색인 0 / 미색인 36, 그중 "발견됨-현재 색인 생성되지 않음" 34).
# ttangstudy.com은 색인 30쪽이나 애드센스 5회 반려로 광고 게재 불가.
# 즉 위 설계의 실제 결과는 "찾을 수 있는 쪽은 광고를 못 달고, 광고를 단 쪽은
# 찾을 수가 없다"였다. 위 주석의 "광고 게재는 색인 여부와 무관하다"는 맞는
# 말이지만, 검색 유입 0인 사이트에 광고를 단 것이 됐다.
#
# 따라서 광고 게재가 가능한 land.free336.com(승인된 free336.com 하위)을
# 유일한 본진으로 삼고 canonical 기본값을 land로 고정한다.
#   land 빌드  : SITE_URL=land.free336.com  CANONICAL_URL=land.free336.com  LAND_NOTE=1
#   ttangstudy : SITE_URL=ttangstudy.com    CANONICAL_URL=land.free336.com
# 기본값을 land로 둔 것은 update-community.yml의 자동 재빌드가 환경변수 없이
# 돌 때 이 결정을 되돌리지 않게 하기 위함이다.
CANONICAL_URL = os.environ.get("CANONICAL_URL", "https://land.free336.com").rstrip("/")
# 날짜 신호 (2026-11-17 신설). LAST_MODIFIED는 빌드일로 자동 갱신된다.
SITE_PUBLISHED = "2026-08-27"
LAST_MODIFIED = date.today().isoformat()
PUBLISHED = {
    "guide-doro-maengji.html": "2026-11-14",
    "guide-sanji-nongji.html": "2026-11-14",
    "guide-gyehoek-inga.html": "2026-11-14",
    "guide-gwolli-gyeyak.html": "2026-11-14",
    "guide-bosang-cheongsan.html": "2026-11-14",
    "tool-maengji.html": "2026-11-14",
    "tool-sallim.html": "2026-11-17",
    "tool-nongji.html": "2026-11-17",
}
# land.free336.com 빌드에서만 추가되는 전용 페이지(임장 노트 다운로드)
LAND = "land.free336.com" in SITE_URL and os.environ.get("LAND_NOTE", "0") == "1"
SITE_NAME = "랜드 마스터 프로 | 경기북부 토지 투자 아카데미"
# 네이버 서치어드바이저 "사이트 소유확인" HTML 태그 방식에서 content 값만 받아서 채우면 됨.
# 예: <meta name="naver-site-verification" content="abcdef1234..."> 에서 abcdef1234... 부분.
NAVER_SITE_VERIFICATION = "4600038de4f3bc5274fce5f172ce95ba03cbd8f3"
STAGE_COLORS = {1: "#2E86DE", 2: "#16B981", 3: "#14B8A6", 4: "#E8A33D", 5: "#E0524B"}
ALL_MODULES = [(stg["num"], m) for stg in STAGES for m in stg["modules"]]

NAV = [
    ("index.html", "🏠 홈"),
    ("stage1.html", "S1. 맹지·도로"),
    ("stage2.html", "S2. 임야·농지"),
    ("stage3.html", "S3. 용도지역"),
    ("stage4.html", "S4. 권리·계약"),
    ("stage5.html", "S5. 토지보상"),
    ("glossary.html", "📖 용어사전"),
    ("tool-maengji.html", "🛣 맹지 판정기"),
    ("tool-sallim.html", "🌳 조성비 계산기"),
    ("tool-nongji.html", "🌾 농지부담금 계산기"),
    ("guide.html", "🌐 토지이음 가이드"),
    ("cases.html", "📂 실전 사례"),
    ("community.html", "💬 커뮤니티"),
]
if LAND:
    NAV.insert(9, ("imjang-note.html", "📥 임장 노트 받기"))

FAVICON = ("data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'>"
           "<text y='.9em' font-size='90'>🧭</text></svg>")

# 쿠팡파트너스 추천 도서 (제목/링크/표지는 운영자가 파트너스 대시보드·상품 페이지에서 직접 가져온 것만 등록)
BOOKS = [
    {"title": "송사무장의 부동산 경매의 기술", "url": "https://link.coupang.com/a/gGuIA6idbw",
     "cover": "https://thumbnail.coupangcdn.com/thumbnails/remote/492x492ex/image/retail/images/511550344228135-15112508-d5eb-430f-9af3-f8990b92aa83.jpg"},
    {"title": "경매 권리분석 이렇게 쉬웠어?", "url": "https://link.coupang.com/a/gGuLLrxRQW",
     "cover": "https://thumbnail.coupangcdn.com/thumbnails/remote/492x492ex/image/retail/images/550400523497541-9d7f4440-390c-4a04-8ef4-ef648048dd59.png"},
    {"title": "싱글맘 부동산 경매로 홀로서기", "url": "https://link.coupang.com/a/gGuN7Zoal2",
     "cover": "https://thumbnail.coupangcdn.com/thumbnails/remote/492x492ex/image/retail/images/2020/03/30/11/3/fe94f518-b366-4b2a-aa94-4abd79e86734.jpg"},
]


def esc(s):
    return html.escape(str(s), quote=True)


BOOK_COVER_COLORS = ["#0EA672", "#2E86DE", "#E0524B", "#E8A33D", "#7C5CF0"]


def book_promo_html(heading="📚 함께 보면 좋은 책"):
    cards = []
    for i, b in enumerate(BOOKS):
        if b.get("cover"):
            cover_inner = '<img src="%s" alt="%s">' % (esc(b["cover"]), esc(b["title"]))
        else:
            cover_inner = (
                '<span class="spine-icon">📖</span><span class="cover-title">%s</span>' % esc(b["title"])
            )
        bg = "" if b.get("cover") else (' style="background:%s;"' % BOOK_COVER_COLORS[i % len(BOOK_COVER_COLORS)])
        cards.append(
            '<a class="book-card" href="%s" target="_blank" rel="nofollow sponsored noopener">'
            '<span class="book-cover"%s><span class="book-badge">쿠팡</span>%s</span>'
            '<span class="book-caption">%s</span>'
            '<span class="book-cta">보러가기 →</span></a>'
            % (esc(b["url"]), bg, cover_inner, esc(b["title"]))
        )
    items = "\n      ".join(cards)
    return """
    <div class="book-promo">
      <h4>%s</h4>
      <div class="book-grid">
      %s
      </div>
      <p class="book-note">이 링크로 구매 시 쿠팡 파트너스 활동의 일환으로 일정액의 수수료를 제공받을 수 있습니다.</p>
    </div>""" % (esc(heading), items)


def community_nudge_html(text):
    return """
    <div class="community-nudge">
      <span class="cn-icon">🙋</span>
      <div class="cn-text"><p>%s</p></div>
      <a class="btn ghost sm" href="community.html">💬 커뮤니티 바로가기</a>
    </div>""" % esc(text)


def note_promo_html():
    return """
    <div class="intro-box" style="margin-top:18px;border-left:4px solid #0f9d6e">
      <b>📥 토지 경매 임장 노트 (무료)</b> — 현장에서 확인할 항목, 취득세 포함 취득원가·세전 수익 계산, A4 인쇄까지 한 파일로.
      <a class="btn ghost sm" href="imjang-note.html">사용법 보고 받기 →</a>
    </div>"""


# ──────────────────────────────────────────────────────────────────
# 이미지·구조화 데이터 (2026-11-17 신설)
#
# 2026-11-17 실측: 42개 페이지에 우리 소유 이미지 0장, og:image 0, JSON-LD 0,
# max-image-preview 0, 발행일 표기 0이었다. 같은 날 경쟁 페이지 24개를 실측한
# 결과 민간 상위 페이지의 본문 이미지는 평균 2.5장이고, '설명형' 쿼리의 1~3위는
# 8~12장이었다. 이미지 0장으로 상위에 있던 건 조문 밀도가 압도적인 .go.kr뿐이다.
#
# max-image-preview:large 는 구글 공식 케이스 스터디에서 CTR +30~79%가 측정된
# 조치다(developers.google.com/search/case-studies/large-images-case-study).
# 이게 없으면 검색결과에 큰 이미지가 아예 안 뜬다.
#
# 이미지는 make_diagrams.py 가 코드로 그린다 — 토지이음·등기소 화면 캡처는
# 저작권 문제가 있어 쓰지 않는다. 도해의 모든 수치는 검증된 조문에서 온다.
# ──────────────────────────────────────────────────────────────────
IMG_DIR = "assets/img"
OG_DEFAULT = "og-default.png"

# 페이지 → (OG 이미지 파일명)
OG_BY_PAGE = {
    "guide-doro-maengji.html": "og-guide-doro-maengji.png",
    "guide-sanji-nongji.html": "og-guide-sanji-nongji.png",
    "guide-gyehoek-inga.html": "og-guide-gyehoek-inga.png",
    "guide-gwolli-gyeyak.html": "og-guide-gwolli-gyeyak.png",
    "guide-bosang-cheongsan.html": "og-guide-bosang-cheongsan.png",
    "tool-maengji.html": "og-tool-maengji.png",
    "tool-sallim.html": "og-tool-sallim.png",
    "tool-nongji.html": "og-tool-sallim.png",
}

# 본문 삽입용 도해 — (파일명, alt, 캡션)
FIGURES = {
    "doro-jeopdo": (
        "doro-jeopdo-yogeon.png",
        "건축법상 도로 너비 4m와 대지가 도로에 접한 길이 2m의 차이를 보여주는 도해. "
        "대지 A는 2m 이상 접해 요건을 충족하고, 대지 B는 2m 미만이라 미달이다.",
        "4m는 도로의 <b>너비</b>(건축법 제2조 제1항 제11호), 2m는 대지가 도로에 "
        "<b>접한 길이</b>(제44조 제1항)입니다. 서로 다른 조문의 숫자입니다."),
    "sanji-bigyo": (
        "sanji-bojeon-junbojeon-bigyo.png",
        "보전산지와 준보전산지의 전용허가기준 적용 범위, 대체산림자원조성비 단가, "
        "가산율, 허가권자를 비교한 표 형태의 도해.",
        "보전산지와 준보전산지가 실제로 갈리는 네 지점입니다. 단가는 "
        "산림청고시 제2026-16호 기준입니다."),
    "sallim-gyesan": (
        "daeche-sallim-gyesan-bangbeop.png",
        "대체산림자원조성비 계산 구조 도해. 산지 구분별 단위면적당 산출금액에 "
        "개별공시지가의 1000분의 1을 더해 단위면적당 금액을 구하고, 전용 면적을 곱한다.",
        "개별공시지가 반영비율은 2025년도 고시부터 <b>1000분의 1</b>입니다. "
        "'공시지가의 1%'로 계산한 자료는 2024년 이전 기준입니다."),
    "deunggi-gujo": (
        "deunggi-pyojebu-gapgu-eulgu.png",
        "등기사항증명서의 표제부·갑구·을구가 각각 무엇을 기록하는지 보여주는 도해. "
        "갑구는 소유권, 을구는 소유권 외의 권리를 기록한다.",
        "소유명의인을 채무자로 하는 소유권 외 권리의 가처분은 을구가 아니라 "
        "<b>갑구</b>에 기록됩니다(부동산등기규칙 제151조 제2항)."),
    "suyong-sijeom": (
        "saeobinjeong-uije-sijeom.png",
        "국토계획법·도시개발법·택지개발촉진법·산업입지법에서 사업인정으로 의제되는 "
        "시점이 각각 다름을 정리한 도해.",
        "같은 '고시'라는 말을 써도 법마다 수용권이 생기는 단계가 다릅니다."),
}


# 페이지별 schema.org 타입. 판정기·계산기는 도구이므로 WebApplication 으로 선언한다.
JSONLD_KIND = {
    "tool-maengji.html": "WebApplication",
    "tool-sallim.html": "WebApplication",
    "tool-nongji.html": "WebApplication",
    "index.html": "WebSite",
    "glossary.html": "CollectionPage",
    "cases.html": "CollectionPage",
}
JSONLD_EXTRA = {
    "tool-maengji.html": {"applicationCategory": "UtilitiesApplication",
                          "operatingSystem": "Web",
                          "offers": {"@type": "Offer", "price": "0",
                                     "priceCurrency": "KRW"}},
    "tool-sallim.html": {"applicationCategory": "FinanceApplication",
                         "operatingSystem": "Web",
                         "offers": {"@type": "Offer", "price": "0",
                                    "priceCurrency": "KRW"}},
}


def figure_html(key, width=1200):
    """본문 도해 1장. alt는 그림이 말하는 내용을 문장으로 적는다 —
    2026-11-17 경쟁 실측에서 alt를 제대로 쓴 페이지는 24개 중 3개뿐이었다."""
    if key not in FIGURES:
        raise SystemExit("build_site: 없는 도해 키 → %s" % key)
    fn, alt, cap = FIGURES[key]
    return ('\n      <figure class="doc-figure">\n'
            '        <img src="%s/%s" alt="%s" width="%d" loading="lazy" decoding="async">\n'
            '        <figcaption>%s</figcaption>\n'
            '      </figure>' % (IMG_DIR, fn, esc(alt), width, cap))


def jsonld(page, title, desc, kind="Article", extra=None):
    """구조화 데이터. 발행일·수정일을 명시해 신선도 신호를 만든다 —
    2026-11-17 실측에서 경쟁 페이지 24개 중 21개가 발행일을 노출하고 있었고
    우리 사이트는 42개 전부 날짜 신호가 0이었다."""
    img = OG_BY_PAGE.get(page, OG_DEFAULT)
    data = {
        "@context": "https://schema.org",
        "@type": kind,
        "headline": title.split(" | ")[0],
        "description": desc,
        "image": ["%s/%s/%s" % (CANONICAL_URL, IMG_DIR, img)],
        "datePublished": PUBLISHED.get(page, SITE_PUBLISHED),
        "dateModified": LAST_MODIFIED,
        "inLanguage": "ko",
        "isAccessibleForFree": True,
        "mainEntityOfPage": {"@type": "WebPage",
                             "@id": "%s/%s" % (CANONICAL_URL, page)},
        "publisher": {"@type": "Organization", "name": "랜드 마스터 프로",
                      "url": CANONICAL_URL},
        "author": {"@type": "Organization", "name": "랜드 마스터 프로",
                   "url": "%s/about.html" % CANONICAL_URL},
    }
    if extra:
        data.update(extra)
    return ('  <script type="application/ld+json">%s</script>\n'
            % json.dumps(data, ensure_ascii=False))


def updated_line(page):
    """본문 하단에 보이는 날짜 표기."""
    return ('\n    <p class="page-updated">발행 %s · 최종 확인 %s</p>'
            % (PUBLISHED.get(page, SITE_PUBLISHED), LAST_MODIFIED))


def shell(page, title, desc, body, extra_scripts="", extra_head=""):
    if LAND and page != "imjang-note.html" and (page.startswith(("case-", "glossary-", "stage")) or page in ("index.html", "cases.html")):
        body = body + note_promo_html()
    nav_html = "\n        ".join(
        '<a href="%s">%s</a>' % (href, label) for href, label in NAV
    )
    return """<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>%(title)s</title>
  <meta name="description" content="%(desc)s">
  <meta name="robots" content="max-image-preview:large, max-snippet:-1, max-video-preview:-1">
  <link rel="canonical" href="%(canon)s/%(page)s">
  <meta property="og:title" content="%(title)s">
  <meta property="og:description" content="%(desc)s">
  <meta property="og:type" content="article">
  <meta property="og:site_name" content="랜드 마스터 프로">
  <meta property="og:locale" content="ko_KR">
  <meta property="og:url" content="%(site)s/%(page)s">
  <meta property="og:image" content="%(canon)s/%(ogimg)s">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="%(title)s">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:image" content="%(canon)s/%(ogimg)s">
  <link rel="icon" href="%(favicon)s">
%(jsonld)s%(naver)s  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Gowun+Batang:wght@400;700&family=Noto+Sans+KR:wght@400;500;700;900&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="assets/style.css">
%(extra_head)s  <script src="assets/config.js"></script>
  <script>
    if (window.LMP_CONFIG && window.LMP_CONFIG.GA_MEASUREMENT_ID) {
      var _gaId = window.LMP_CONFIG.GA_MEASUREMENT_ID;
      var _gaS = document.createElement('script');
      _gaS.async = true;
      _gaS.src = 'https://www.googletagmanager.com/gtag/js?id=' + _gaId;
      document.head.appendChild(_gaS);
      window.dataLayer = window.dataLayer || [];
      function gtag(){dataLayer.push(arguments);}
      gtag('js', new Date());
      gtag('config', _gaId);
    }
  </script>
  <script src="assets/facts-data.js"></script>
  <script src="assets/app.js" defer></script>
%(extra)s</head>
<body>
  <div class="app-shell">
    <aside class="site-sidebar">
      <a class="brand" href="index.html"><span aria-hidden="true">🧭</span><b>Land Master Pro</b><span>경기북부 토지 탐사대</span></a>
      <nav class="site-nav">
        %(nav)s
      </nav>
    </aside>
    <div class="site-col">
      <header class="site-header">
        <div class="header-inner">
          <div class="header-tools">
            <input type="text" id="headerSearch" class="search-input" placeholder="🧭 현장 검색">
            <span class="streak-chip" id="streakChip">🔥 1일 연속</span>
            <span class="xp-chip" id="xpChip">Lv.1 토지 견습생 · 0 XP</span>
          </div>
        </div>
      </header>
      <div class="search-overlay" id="searchOverlay">
        <div class="search-panel" id="searchResults"></div>
      </div>
      <div class="ad-interstitial hidden" id="adInterstitial">
        <div class="ad-slot-card">
          <div class="ad-slot-label"></div>
          <div class="ad-slot-box" id="adSlotBox"></div>
          <button class="btn ghost sm" id="adSlotClose" type="button">닫고 계속하기 →</button>
        </div>
      </div>
      <main>
%(body)s
      </main>
      <footer class="site-footer">
        <div class="footer-inner">
          <div>
            <a href="about.html">사이트 소개·문의</a>
            <a href="privacy.html">개인정보처리방침</a>
          </div>
          <p class="disclaimer">본 사이트의 모든 콘텐츠는 일반적인 정보 제공을 목적으로 하며, 법률·세무·투자 자문이 아닙니다.
          법령·조례·세율은 개정될 수 있고 지자체마다 기준이 다르므로, 실제 거래 전 반드시 해당 기관과 전문가(변호사·세무사·감정평가사 등)의 확인을 받으시기 바랍니다.
          이 포스팅은 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다.
          &copy; %(year)s Land Master Pro</p>
        </div>
      </footer>
    </div>
  </div>
%(scripts)s</body>
</html>
""" % {
        "title": esc(title), "desc": esc(desc), "site": SITE_URL,
        "canon": CANONICAL_URL, "page": page,
        "ogimg": "%s/%s" % (IMG_DIR, OG_BY_PAGE.get(page, OG_DEFAULT)),
        "jsonld": jsonld(page, title, desc, JSONLD_KIND.get(page, "Article"),
                         JSONLD_EXTRA.get(page)),
        "favicon": FAVICON, "nav": nav_html, "body": body,
        "year": date.today().year, "extra": "", "extra_head": extra_head,
        "scripts": extra_scripts,
        "naver": ('  <meta name="naver-site-verification" content="%s">\n' % NAVER_SITE_VERIFICATION) if NAVER_SITE_VERIFICATION else "",
    }


# ---------------------------------------------------------------- 스테이지 페이지
def module_html(m):
    sub = m["sub"]
    f = FACTS[sub]
    quiz = m["quiz"]
    opts = "\n        ".join(
        '<button class="quiz-opt" type="button">%s</button>' % esc(o) for o in quiz["opts"]
    )
    tags_html = "".join('<span class="tag-pill">#%s</span>' % esc(t) for t in f["tags"])
    return """
    <div class="module-card" data-module="%(sub)s" id="mod-%(sub)s" data-ox-answer="%(ox_answer)s" data-snap="%(snap)s">
      <div class="mod-top">
        <span class="mod-num">관문 %(sub)s</span>
        <span class="diff-badge" style="color:%(color)s; border-color:%(color)s;">%(diff)s</span>
      </div>
      <h3>%(name)s<span class="done-badge">✔ 클리어</span></h3>

      <p class="hook-q">🤔 %(hook)s</p>
      <p class="ox-statement">📝 OX 퀴즈 — <b>%(ox_text)s</b></p>
      <div class="ox-row">
        <button class="ox-btn" data-val="true">⭕ 맞다</button>
        <button class="ox-btn" data-val="false">❌ 아니다</button>
      </div>
      <div class="ox-feedback"></div>
      <button class="ox-retry-btn hidden" type="button">🔄 다시 풀기</button>
      <div class="tag-row">%(tags)s</div>

      <button class="more-btn" type="button" aria-expanded="false">🔍 실전 사례·전체 해설 더보기 (심화 퀴즈 포함)</button>

      <div class="deep-dive hidden">
        <div class="lesson-box"><b>📖 핵심 가이드</b><br>%(core)s</div>
        <div class="case-box">
          <div class="ct">📌 %(case_t)s</div>
          <div class="cs">💡 %(case_s)s</div>
        </div>
        <div class="trap-box"><b>💥 실무 함정:</b> %(trap)s</div>
        <div class="quiz-box" data-module="%(sub)s" data-ans="%(ans)d" data-exp="%(exp)s" data-wrong="%(wrong)s">
          <p class="q">⚔️ 심화 퀴즈 %(sub)s. %(q)s</p>
          %(opts)s
          <div class="quiz-feedback"></div>
        </div>
      </div>
    </div>""" % {
        "sub": sub, "diff": f["difficulty"], "color": DIFFICULTY_COLOR[f["difficulty"]],
        "name": esc(m["name"]), "hook": esc(f["hook"]), "ox_text": esc(f["ox"]),
        "ox_answer": "true" if f["ox_answer"] else "false", "snap": esc(f["snap"]), "tags": tags_html,
        "core": m["core"], "case_t": esc(m["case_t"]), "case_s": esc(m["case_s"]), "trap": esc(m["trap"]),
        "ans": quiz["ans"], "exp": esc(quiz["exp"]), "wrong": esc(quiz["wrong"]),
        "q": esc(quiz["q"]), "opts": opts,
    }


def build_stage(stg):
    mods = "\n".join(module_html(m) for m in stg["modules"])
    color = STAGE_COLORS[stg["num"]]
    dots = "".join(
        '<i style="background:%s" title="관문 %s · %s"></i>' % (
            DIFFICULTY_COLOR[FACTS[m["sub"]]["difficulty"]], m["sub"], FACTS[m["sub"]]["difficulty"]
        ) for m in stg["modules"]
    )
    body = """
    <div class="page-head">
      <h1 style="color:%(color)s;">%(title)s</h1>
      <p>%(desc)s</p>
      <div class="diff-dots">난이도 흐름 &nbsp;%(dots)s&nbsp; (초급 → 고급 순으로 배치됨)</div>
    </div>
    <div class="progress-wrap" data-stage-progress="%(num)d">
      <div class="progress-title"><span>이 스테이지 진행도</span><span data-progress-label>0/5 관문 완료 (0%%)</span></div>
      <div class="progress-bar-bg"><div class="progress-bar-fill" style="background:%(color)s;"></div></div>
    </div>
    <div class="intro-box" style="border-left-color:%(color)s;">%(intro)s</div>
    %(mods)s
    %(books)s
    %(nudge)s
    <div class="ad-slot"></div>
    <div class="stage-nav">%(prev)s%(next)s</div>""" % {
        "title": esc(stg["title"]), "desc": esc(stg["desc"]), "num": stg["num"], "color": color, "dots": dots,
        "intro": esc(stg["intro"]), "mods": mods,
        "books": book_promo_html() if stg["num"] in (4, 5) else "",
        "nudge": community_nudge_html(
            "%s 관련 궁금한 점이나 실제 경험담이 있다면, 커뮤니티에서 다른 학습자들과 나눠보세요." % stg["title"]
        ),
        "prev": ('<a class="btn ghost" href="stage%d.html">← 이전 스테이지</a>' % (stg["num"] - 1)) if stg["num"] > 1 else "",
        "next": (
            '<a class="btn next-stage-link" href="stage%d.html">다음 스테이지 →</a>' % (stg["num"] + 1)
        ) if stg["num"] < 5 else (
            '<div class="stage-done">🎉 <b>5개 스테이지, 25개 관문을 모두 둘러봤습니다.</b><br>'
            '실전 사례와 커뮤니티도 확인해 보세요.'
            '<div class="stage-done-actions">'
            '<a class="btn ghost" href="index.html">🏠 홈으로</a>'
            '<a class="btn" href="community.html">💬 커뮤니티에서 후기 남기기</a>'
            '</div></div>'
        ),
    }
    page = "stage%d.html" % stg["num"]
    write(page, shell(page, "%s | Land Master Pro" % stg["title"], stg["desc"], body))


# ---------------------------------------------------------------- 홈
def build_index():
    cards = ""
    for stg in STAGES:
        color = STAGE_COLORS[stg["num"]]
        dots = "".join(
            '<i style="background:%s"></i>' % DIFFICULTY_COLOR[FACTS[m["sub"]]["difficulty"]]
            for m in stg["modules"]
        )
        cards += """
      <a class="stage-card" href="stage%(num)d.html" data-mini-stage="%(num)d">
        <span class="node-badge" style="background:%(color)s; border-color:%(color)s;">%(num)d</span>
        <div class="stage-card-body">
          <span class="s-num" style="color:%(color)s;">STAGE %(num)d</span>
          <h3>%(menu)s</h3>
          <p>%(desc)s</p>
          <div class="mini-dots">%(dots)s</div>
          <div class="mini-bar"><i style="background:%(color)s;"></i></div>
          <div class="mini-label">0/5 관문 완료</div>
        </div>
      </a>""" % {"num": stg["num"], "menu": esc(stg["menu"].split(". ", 1)[1]), "desc": esc(stg["desc"]),
                 "color": color, "dots": dots}

    # 전체 상식 카드(검색/필터 대상)
    fact_chips = ""
    for stage_num, m in ALL_MODULES:
        f = FACTS[m["sub"]]
        blob = esc(" ".join([m["name"], f["hook"], f["snap"], " ".join(f["tags"])]))
        tag_html = "".join('<span class="tag-pill sm">#%s</span>' % esc(t) for t in f["tags"][:3])
        fact_chips += """
      <a class="fact-chip" href="stage%(stage)d.html#mod-%(sub)s" data-diff="%(diff)s" data-search="%(search)s">
        <div class="fc-top"><span class="diff-dot" style="background:%(color)s"></span><span class="fc-stage">S%(stage)d · 관문 %(sub)s</span></div>
        <div class="fc-q">%(hook)s</div>
        <div class="fc-tags">%(tags)s</div>
      </a>""" % {
            "sub": m["sub"], "stage": stage_num, "diff": f["difficulty"], "color": DIFFICULTY_COLOR[f["difficulty"]],
            "search": blob, "hook": esc(f["hook"]), "tags": tag_html,
        }

    top_tags = ["도로", "임야", "농지", "용도지역", "계약", "보상", "등기부", "산지전용", "토지이음"]
    tag_chip_html = "".join('<button class="chip tagchip" data-tag="%s" type="button">#%s</button>' % (esc(t), esc(t)) for t in top_tags)

    body = """
    <div class="site-hero">
      <div class="sh-eyebrow"><span class="dot"></span>이런 분들을 위해 만들었습니다</div>
      <h2 class="sh-h1">
        <div class="sh-l1">30분짜리 인강, 끝까지 본 적 있나요?</div>
        <div class="sh-l2">5분 OX 한 장이면<br>토지 공부는 충분합니다</div>
      </h2>
      <div class="sh-compare">
        <div><span class="dash">—</span> 인강·VOD 완주율 <b>5%% 미만</b></div>
        <div><span class="dash">—</span> Land Master Pro <b>OX 5분 학습 사이클</b></div>
      </div>
      <a class="sh-cta" href="stage1.html">🧭 5분 학습 시작하기</a>
      <div class="sh-stats">
        <div class="stat"><b>%(n_stage)d</b><span>스테이지</span></div>
        <div class="stat"><b>%(n_mod)d</b><span>실전 관문</span></div>
        <div class="stat"><b>%(n_glo)d</b><span>용어사전</span></div>
      </div>
      <svg class="sh-parcel" viewBox="0 0 640 480" preserveAspectRatio="xMidYMid meet">
        <defs>
          <linearGradient id="terrainFade" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%%" stop-color="#0EA672" stop-opacity="0.10"/>
            <stop offset="100%%" stop-color="#0EA672" stop-opacity="0"/>
          </linearGradient>
        </defs>
        <path d="M0,300 Q120,260 240,290 T480,270 T640,300 L640,480 L0,480 Z" fill="url(#terrainFade)"/>
        <path d="M-10,340 Q140,300 300,335 T640,320" fill="none" stroke="#0EA672" stroke-width="1" stroke-opacity="0.22"/>
        <path d="M-10,395 Q160,360 320,390 T640,375" fill="none" stroke="#0EA672" stroke-width="1" stroke-opacity="0.16"/>
        <polygon points="330,60 560,140 520,360 300,420 250,220" fill="rgba(14,166,114,0.05)" stroke="#0EA672" stroke-width="2" stroke-dasharray="7 6"/>
        <circle cx="330" cy="60" r="5" fill="#2EE6A8"/><circle cx="560" cy="140" r="5" fill="#2EE6A8"/>
        <circle cx="520" cy="360" r="5" fill="#2EE6A8"/><circle cx="300" cy="420" r="5" fill="#2EE6A8"/><circle cx="250" cy="220" r="5" fill="#2EE6A8"/>
        <text x="560" y="130" font-size="12" font-weight="700" fill="#6B7B72">N37.74</text>
        <text x="250" y="210" font-size="12" font-weight="700" fill="#6B7B72">E127.05</text>
        <g transform="translate(555,395)" opacity="0.55">
          <circle r="19" fill="none" stroke="#0EA672" stroke-width="1.5"/>
          <path d="M0,-15 L4,0 L0,15 L-4,0 Z" fill="#0EA672"/>
          <text x="0" y="-24" font-size="10" font-weight="800" fill="#6B7B72" text-anchor="middle">N</text>
        </g>
      </svg>
    </div>

    <div class="page-head">
      <h1>경기북부 토지 투자, 게임처럼 정복한다</h1>
      <p>맹지 탈출부터 토지보상까지 — 25개 관문 실전 학습 + 용어사전 + 실전 사례</p>
    </div>

    <div class="fact-hero" id="factHero">
      <div class="fh-top">
        <span class="fh-label">오늘의 현장 상식</span>
        <span class="fh-count" id="factSeenCount">0개 확인함</span>
      </div>
      <div class="fh-card" id="fhCard">
        <div class="fh-diff" id="fhDiff"></div>
        <p class="fh-q" id="fhQ"></p>
        <p class="fh-ox-statement">OX 퀴즈 — <b id="fhOxText"></b></p>
        <div class="fh-ox">
          <button class="ox-btn lg" id="fhTrue">⭕ 맞다</button>
          <button class="ox-btn lg" id="fhFalse">❌ 아니다</button>
        </div>
        <div class="fh-feedback" id="fhFeedback"></div>
      </div>
      <div class="fh-actions">
        <button class="btn ghost sm" id="fhPrev">← 이전 상식</button>
        <button class="btn sm" id="fhRandom">🎲 아무거나 뽑기</button>
        <button class="btn ghost sm" id="fhNext">다음 상식 →</button>
        <button class="btn ghost sm" id="fhShare">🔗 공유용 문구 복사</button>
      </div>
    </div>

    <div class="search-box">
      <input type="text" id="globalSearch" class="field" placeholder="🔍 궁금한 키워드로 검색 (예: 맹지, 계획관리지역, 분묘기지권, 등기부...)">
      <div class="filter-row">
        <button class="chip diffchip active" data-diff="전체" type="button">전체 난이도</button>
        <button class="chip diffchip" data-diff="초급" type="button">🟢 초급</button>
        <button class="chip diffchip" data-diff="중급" type="button">🟡 중급</button>
        <button class="chip diffchip" data-diff="고급" type="button">🔴 고급</button>
      </div>
      <div class="filter-row">%(tagchips)s</div>
      <p class="search-count" id="searchCount">전체 25개 상식 표시 중</p>
      <div class="fact-grid" id="factGrid">%(chips)s</div>
    </div>

    <h2 class="section-h">학습 로드맵 (5스테이지 · 25개 관문)</h2>
    <div class="trail-map">%(cards)s</div>

    <div class="grid">
      <a class="stage-card plain" href="guide.html">
        <span class="s-num" style="color:var(--green);">TOOL</span>
        <h3>🌐 토지이음 완벽 활용 가이드</h3>
        <p>토지 실사의 시작이자 끝, 국토부 토지이음(eum.go.kr)을 단계별로 뜯어보는 실무 가이드.</p>
        <div class="mini-label">바로가기 →</div>
      </a>
      <a class="stage-card plain" href="community.html">
        <span class="s-num" style="color:var(--blue);">LOUNGE</span>
        <h3>💬 토지 마스터 라운지</h3>
        <p>회원 전용 커뮤니티. 투자 고민, 임장 후기, 서류 분석 질문을 나누는 공간입니다.</p>
        <div class="mini-label">바로가기 →</div>
      </a>
    </div>

    <div class="ad-slot"></div>

    <div class="card">
      <h3>이 사이트는</h3>
      <p style="font-size:0.98em;">
        수도권 개발 축이 북쪽으로 이동하면서 경기북부의 토지 시장이 움직이고 있습니다.
        그러나 토지는 아파트와 달리 규제 체계(국토계획법·농지법·산지관리법·군사기지법…)를 모르면 서류 한 줄 차이로 자산 가치가 갈리는 시장입니다.
        이 사이트는 30년 실무 경험을 바탕으로, 흩어져 있는 공공 정보(고시·공고, 토지이음)를 읽는 눈과
        실전에서 바로 쓰는 체크리스트를 게임처럼 학습할 수 있게 만들었습니다.
      </p>
    </div>""" % {
        "cards": cards, "chips": fact_chips, "tagchips": tag_chip_html,
        "n_stage": len(STAGES), "n_mod": len(ALL_MODULES), "n_glo": len(GLOSSARY),
    }
    write("index.html", shell(
        "index.html", SITE_NAME,
        "맹지 탈출, 임야·농지, 용도지역, 권리분석, 토지보상까지 — 경기북부 토지 투자를 25개 관문으로 배우는 실전 학습 사이트. 용어사전과 실전 사례 해설 제공.",
        body))


def build_facts_data():
    facts_json = json.dumps(
        [{"sub": m["sub"], "hook": FACTS[m["sub"]]["hook"], "ox": FACTS[m["sub"]]["ox"],
          "answer": FACTS[m["sub"]]["ox_answer"], "snap": FACTS[m["sub"]]["snap"],
          "diff": FACTS[m["sub"]]["difficulty"], "stage": stage_num, "name": m["name"]}
         for stage_num, m in ALL_MODULES],
        ensure_ascii=False,
    )
    write(os.path.join("assets", "facts-data.js"), "window.LMP_FACTS = %s;\n" % facts_json)


# ---------------------------------------------------------------- 공고 와처
SEED_NOTICES = {
    "generated_at": None,
    "source_note": "기본 링크 모음 — 자동 수집기(crawler) 실행 후 실제 공고 목록으로 대체됩니다",
    "notices": [
        {"region": "남양주시", "category": "공식 게시판", "title": "남양주시청 고시·공고 게시판 바로가기", "date": "", "link": "https://www.nyj.go.kr"},
        {"region": "의정부시", "category": "공식 게시판", "title": "의정부시청 고시·공고 게시판 바로가기", "date": "", "link": "https://www.ui4u.go.kr"},
        {"region": "양주시", "category": "공식 게시판", "title": "양주시청 고시·공고 게시판 바로가기", "date": "", "link": "https://www.yangju.go.kr"},
        {"region": "동두천시", "category": "공식 게시판", "title": "동두천시청 고시·공고 게시판 바로가기", "date": "", "link": "https://www.ddc21.net"},
        {"region": "포천시", "category": "공식 게시판", "title": "포천시청 고시·공고 게시판 바로가기", "date": "", "link": "https://www.pocheon.go.kr"},
        {"region": "연천군", "category": "공식 게시판", "title": "연천군청 고시·공고 게시판 바로가기", "date": "", "link": "https://www.yeoncheon.go.kr"},
        {"region": "경기도", "category": "공식 게시판", "title": "경기도청 고시·공고 바로가기", "date": "", "link": "https://www.gg.go.kr"},
        {"region": "LH", "category": "토지보상·택지", "title": "LH 한국토지주택공사 공고 바로가기", "date": "", "link": "https://www.lh.or.kr"},
        {"region": "토지이음", "category": "규제 확인", "title": "토지이음 — 토지이용계획·규제 열람", "date": "", "link": "https://www.eum.go.kr"},
    ],
}


# ---------------------------------------------------------------- 용어사전
def build_glossary():
    """용어사전 허브(glossary.html) — 28개 용어 전체를 한 페이지에 수록.

    이력:
      2026-09-27 용어마다 있던 개별 페이지를 이 한 장으로 통합하고 개별 URL을
                 noindex 리디렉트로 바꿨다. 페이지당 본문이 400자대라
                 애드센스가 '가치가 별로 없는 콘텐츠'로 반려했기 때문.
      2026-10-13 그 조치가 검색 노출의 83%가 나오던 착지 페이지를 없앤 것이
                 서치콘솔에서 확인됐다(28일 노출 379 / 클릭 3 / CTR 0.8%).
                 그래서 노출이 실제로 나오는 용어만 content_terms.TERMS 에
                 본문 1,500자 이상으로 다시 쓰고 build_terms()가 개별 페이지를
                 만든다. 이 허브는 그 용어에 '자세히 보기' 링크를 단다.
    """
    slugify_check()
    toc_groups, sections = [], []
    for gkey, glabel, glink, gnavlabel in GROUPS:
        terms = [t for t in GLOSSARY if t["group"] == gkey]
        if not terms:
            continue
        toc_links = " \u00b7 ".join(
            '<a href="%s">%s</a>' % (
                TERM_PAGES.get(t["slug"], "#term-%s" % t["slug"]),
                esc(t["term"]),
            )
            for t in terms
        )
        toc_groups.append(
            '<div class="toc-group"><b>%s</b><div class="toc-links">%s</div></div>'
            % (esc(glabel), toc_links)
        )
        entries = "\n      ".join(
            '<article class="term-entry" id="term-%(slug)s">\n        <h3>%(term)s</h3>\n'
            '        <p class="term-tagline">%(tagline)s</p>\n        <p>%(desc)s</p>\n'
            '        <div class="trap-box"><b>\U0001F4A1 실무 포인트:</b> %(point)s</div>%(more)s\n      </article>' % {
                "slug": t["slug"], "term": esc(t["term"]), "tagline": esc(t["tagline"]),
                "desc": t["body"], "point": t["point"],
                "more": (
                    '\n        <p class="term-more"><a class="btn ghost sm" href="%s">'
                    '%s 근거 법령·확인 절차까지 자세히 보기 →</a></p>'
                    % (TERM_PAGES[t["slug"]], esc(t["term"]))
                ) if t["slug"] in TERM_PAGES else "",
            }
            for t in terms
        )
        gd = GUIDE_BY_GROUP.get(gkey)
        lead = ('이 주제는 <a href="%s">%s 스테이지</a>에서 실전 퀴즈로 이어집니다.'
                % (glink, esc(gnavlabel)))
        if gd:
            lead += (' 근거 조문과 판단 순서는 <a href="guide-%s.html"><b>%s</b></a>에 '
                     '모아 두었습니다.' % (gd["slug"], esc(gd["h1"])))
        sections.append(
            '<section class="term-section" id="group-%(gkey)s">\n      <h2>%(glabel)s</h2>\n'
            '      <p class="term-section-lead">%(lead)s</p>\n'
            '      %(entries)s\n    </section>' % {
                "gkey": gkey, "glabel": esc(glabel), "lead": lead,
                "entries": entries,
            }
        )
    body = """
    <div class="page-head">
      <h1>\U0001F4D6 토지 투자 용어사전</h1>
      <p>초보자가 가장 많이 막히는 용어 %(count)d개를 한 페이지에 모았습니다</p>
    </div>
    <div class="intro-box">
      법령·행정 용어는 사전 그대로 읽으면 더 헷갈립니다. 실제 투자 판단에 필요한 만큼만,
      정의와 실무에서 걸리는 지점을 함께 정리했습니다. 아래 목차에서 용어를 누르면 해당 설명으로 바로 이동합니다.
    </div>
    <section class="guide-index">
      <h2>📑 주제별 심층 가이드</h2>
      <p class="term-section-lead">근거 조문·기준 숫자·판단 순서를 주제별로 모은 레퍼런스입니다.
      용어 하나가 아니라 그 주제에서 걸리는 조문 전체를 한 번에 봅니다.</p>
      <div class="guide-cards">
        %(guides)s
      </div>
    </section>
    <nav class="term-toc" aria-label="용어 목차">
      %(toc)s
    </nav>
    %(sections)s
    <div class="ad-slot"></div>""" % {
        "count": len(GLOSSARY),
        "toc": "\n      ".join(toc_groups),
        "sections": "\n    ".join(sections),
        "guides": "\n        ".join(
            '<a class="guide-card" href="guide-%s.html"><b>%s</b>'
            '<span>%s</span><em>다루는 용어 %d개</em></a>'
            % (g["slug"], esc(g["h1"]), esc(g["tagline"]), len(g["order"]))
            for g in GUIDES),
    }
    write("glossary.html", shell(
        "glossary.html",
        "토지 투자 용어사전 \u2014 맹지·용도지역·보상 용어 %d개 정리 | Land Master Pro" % len(GLOSSARY),
        "맹지, 접도의무, 보전산지, 용도지역, 건폐율, 지구단위계획, 토지보상까지 토지 투자에서 막히는 용어 %d개를 정의와 실무 포인트로 한 페이지에 정리했습니다." % len(GLOSSARY),
        body))

def build_guides():
    """주제별 심층 가이드(guide-<slug>.html) — content_guides.GUIDES 기준.

    2026-11-14 신설. 2026-10-13/14에 만든 용어 상세 18개(glossary-<slug>.html)를
    5개 가이드로 통합하고 개별 URL은 폐기한다. 사유와 근거 데이터는
    content_guides.py 상단 주석 참고. 본문의 법령 서술은 content_terms /
    content_terms2 의 검증된 내용을 그대로 옮긴 것이므로, 용어 데이터를
    고치면 가이드에도 자동 반영된다.
    """
    guides_check()
    group_meta = {g[0]: g for g in GROUPS}
    gloss_meta = {t["slug"]: t for t in GLOSSARY}
    case_by_group = {}
    for c in CASES:
        case_by_group.setdefault(c.get("group"), []).append(c)

    for gd in GUIDES:
        gkey, glabel, glink, gnavlabel = group_meta[gd["group"]]
        terms = [TERM_DATA[s] for s in gd["order"]]

        # ── 목차
        toc = " \u00b7 ".join(
            '<a href="#term-%s">%s</a>' % (t["slug"], esc(t["term"])) for t in terms
        )

        # ── 숫자 표
        num_rows = "\n        ".join(
            "<tr><td>%s</td><td><b>%s</b></td><td class=\"law-cell\">%s</td></tr>"
            % (item, value, law)
            for item, value, law in gd["numbers"]
        )
        numbers_html = (
            '<h2 id="numbers">%s</h2>\n      <div class="table-scroll"><table>\n'
            '        <thead><tr><th>항목</th><th>기준</th><th>근거 조문</th></tr></thead>\n'
            '        <tbody>\n        %s\n        </tbody>\n      </table></div>'
            % (esc(gd["numbers_head"]), num_rows)
        )

        # ── 비교표 (있는 가이드만)
        compare_html = ""
        if gd.get("compare"):
            cols = gd["compare_cols"]
            ncol = len([c for c in cols if c])
            head = "".join("<th>%s</th>" % esc(c) for c in cols if c)
            rows = "\n        ".join(
                "<tr>%s</tr>" % "".join(
                    ("<td><b>%s</b></td>" % cell) if i == 0 else ("<td>%s</td>" % cell)
                    for i, cell in enumerate(row[:ncol])
                )
                for row in gd["compare"]
            )
            compare_html = (
                '<h2 id="compare">%s</h2>\n      <div class="table-scroll"><table>\n'
                '        <thead><tr>%s</tr></thead>\n        <tbody>\n        %s\n'
                '        </tbody>\n      </table></div>'
                % (esc(gd["compare_head"]), head, rows)
            )

        # ── 판단 순서
        flow_html = (
            '<h2 id="flow">%s</h2>\n      <ol class="flow-list">\n        %s\n      </ol>'
            % (esc(gd["flow_head"]),
               "\n        ".join("<li>%s</li>" % step for step in gd["flow"]))
        )

        # ── 자주 틀리는 지점
        mis_html = (
            '<h2 id="mistakes">%s</h2>\n      %s'
            % (esc(gd["mistakes_head"]),
               "\n      ".join(
                   '<div class="mistake-box"><p class="mistake-claim">%s</p>'
                   '<p class="mistake-real">%s</p></div>' % (esc(claim), real)
                   for claim, real in gd["mistakes"]))
        )

        # ── 용어별 상세 (검증된 본문을 그대로 옮긴다)
        term_blocks = []
        for t in terms:
            secs = "\n        ".join(
                "<h4>%s</h4>\n        %s" % (esc(stitle), sbody)
                for stitle, sbody in t["sections"]
            )
            law_rows = "\n          ".join(
                "<tr><td><b>%s</b></td><td>%s</td></tr>" % (esc(name), esc(gist))
                for name, gist in t["laws"]
            )
            checks = "\n          ".join("<li>%s</li>" % esc(c) for c in t["checks"])
            rel = []
            for slug in t["related"]:
                if slug not in gloss_meta:
                    continue
                rel.append('<a href="%s">%s</a>' % (
                    TERM_PAGES.get(slug, "glossary.html#term-%s" % slug),
                    esc(gloss_meta[slug]["term"])))
            rel_html = ""
            if rel:
                rel_html = ('\n        <p class="term-related-inline">함께 보기: %s</p>'
                            % " \u00b7 ".join(rel))
            term_blocks.append(
                '<section class="guide-term" id="term-%(slug)s">\n'
                '        <h3>%(term)s</h3>\n'
                '        <p class="term-tagline">%(tagline)s</p>\n'
                '        %(secs)s\n'
                '        <h4>근거 법령</h4>\n'
                '        <div class="table-scroll"><table>\n'
                '          <thead><tr><th style="width:38%%">조문</th><th>핵심 내용</th></tr></thead>\n'
                '          <tbody>\n          %(laws)s\n          </tbody>\n        </table></div>\n'
                '        <h4>계약 전에 확인할 것</h4>\n        <ol>\n          %(checks)s\n        </ol>\n'
                '        <div class="trap-box"><b>\U0001F4A5 실무 함정:</b> %(trap)s</div>%(rel)s\n'
                '      </section>' % {
                    "slug": t["slug"], "term": esc(t["term"]), "tagline": esc(t["tagline"]),
                    "secs": secs, "laws": law_rows, "checks": checks,
                    "trap": esc(t["trap"]), "rel": rel_html,
                })

        # ── 관련 실전 사례
        cases_html = ""
        rel_cases = case_by_group.get(gd["group"], [])
        if rel_cases:
            cases_html = (
                '\n    <div class="term-related">\n      <h4>이 주제의 실전 사례</h4>\n      %s\n    </div>'
                % "\n      ".join('<a href="case-%s.html">%s</a>' % (c["slug"], esc(c["title"]))
                                  for c in rel_cases))

        body_g = """
    <div class="page-head">
      <span class="term-badge">%(glabel)s</span>
      <h1>%(h1)s</h1>
      <p>%(tagline)s</p>
    </div>
    <div class="doc term-detail">
      <div class="intro-box">%(intro)s</div>
      %(figure)s
      <nav class="guide-toc" aria-label="이 가이드에서 다루는 용어">
        <b>이 가이드에서 다루는 용어</b>
        <div class="toc-links">%(toc)s</div>
      </nav>
      %(numbers)s
      %(compare)s
      %(flow)s
      %(mistakes)s
      <h2 id="terms">용어별 상세</h2>
      %(terms)s
      <p class="note-line">\u203b 위 조문은 %(verified)s 국가법령정보센터 원문과 대조한 내용입니다.
      법령은 개정될 수 있고, 조례로 기준이 달라지는 항목은 해당 시·군·구 조례를 직접 확인하십시오.</p>
      <p><a class="btn ghost sm" href="%(glink)s">%(gnavlabel)s 스테이지에서 실전 퀴즈로 이어서 보기 \u2192</a></p>
    </div>%(cases)s
    %(nudge)s
    <div class="ad-slot"></div>
    <p class="term-back"><a href="glossary.html">\u2190 용어사전 전체 목록(%(count)d개)</a></p>%(updated)s""" % {
            "updated": updated_line("guide-%s.html" % gd["slug"]),
            "glabel": esc(glabel), "h1": esc(gd["h1"]), "tagline": esc(gd["tagline"]),
            "figure": figure_html(gd["figure"]) if gd.get("figure") else "",
            "intro": gd["intro"], "toc": toc, "numbers": numbers_html,
            "compare": compare_html, "flow": flow_html, "mistakes": mis_html,
            "terms": "\n      ".join(term_blocks), "verified": gd["verified"],
            "glink": glink, "gnavlabel": esc(gnavlabel), "cases": cases_html,
            "count": len(GLOSSARY),
            "nudge": community_nudge_html(
                "이 주제로 막힌 물건이 있으십니까? 커뮤니티에 상황을 남겨주시면 확인 순서를 같이 짚어 드립니다."
            ),
        }
        write("guide-%s.html" % gd["slug"], shell(
            "guide-%s.html" % gd["slug"], "%s | Land Master Pro" % gd["title"],
            gd["desc"], body_g))


def build_cases():
    cases_slugify_check()
    group_meta = {g[0]: g for g in GROUPS}

    # ---- 색인 페이지 (cases.html) ----
    sections = []
    for gkey, glabel, glink, gnavlabel in GROUPS:
        items = [c for c in CASES if c["group"] == gkey]
        if not items:
            continue
        cards = "\n      ".join(
            '<a class="glossary-card" href="case-%s.html"><b>%s</b><span>%s</span></a>'
            % (c["slug"], esc(c["title"]), esc(c["tagline"]))
            for c in items
        )
        sections.append(
            '<div class="glossary-group">\n'
            '      <h3>%s <a class="glossary-group-link" href="%s">%s 자세히 보기 →</a></h3>\n'
            '      <div class="glossary-grid">\n      %s\n      </div>\n    </div>'
            % (esc(glabel), glink, esc(gnavlabel), cards)
        )
    body = """
    <div class="page-head">
      <h1>📂 실전 사례 모음</h1>
      <p>실제로 많이 묻는 상황을 골라, 확인 순서와 근거 법령까지 정리했습니다 (%(count)d건)</p>
    </div>
    <div class="intro-box">
      이론보다 사례가 빠릅니다. 각 사례는 "무엇이 문제인가 → 법령은 무엇을 요구하는가 →
      직접 확인하는 방법" 순서로 정리했습니다. 개별 물건의 가치 판단이 아니라 확인 절차를 익히는 용도입니다.
    </div>
    %(sections)s
    <div class="ad-slot"></div>""" % {
        "count": len(CASES), "sections": "\n    ".join(sections),
    }
    write("cases.html", shell(
        "cases.html", "실전 사례 모음 | Land Master Pro",
        "현황도로·관리지역 세분·경매 도로 수용 여부 등 실제 사례를 기준으로 확인 순서와 근거 법령을 정리.",
        body))

    # ---- 개별 사례 페이지 (case-<slug>.html) ----
    for c in CASES:
        gkey, glabel, glink, gnavlabel = group_meta[c["group"]]
        same_group = [x for x in CASES if x["group"] == c["group"] and x["slug"] != c["slug"]]
        related_html = ""
        if same_group:
            related_items = "\n        ".join(
                '<a href="case-%s.html">%s</a>' % (x["slug"], esc(x["title"]))
                for x in same_group[:6]
            )
            related_html = (
                '\n    <div class="term-related">\n      <h4>%s 관련 다른 사례</h4>\n      <div class="term-related-links">\n        %s\n      </div>\n    </div>'
                % (esc(glabel), related_items)
            )
        body_c = """
    <div class="page-head">
      <span class="term-badge">%(group)s</span>
      <h1>%(title)s</h1>
      <p>%(tagline)s</p>
    </div>
    <div class="doc">
      %(bodyhtml)s
      <div class="trap-box"><b>💡 핵심 정리:</b> %(point)s</div>
      <p><a class="btn ghost sm" href="%(glink)s">%(gnavlabel)s 스테이지에서 실전 퀴즈로 이어서 보기 →</a></p>
    </div>%(related)s
    %(nudge)s
    <div class="ad-slot"></div>
    <p class="doc-back"><a href="cases.html">← 실전 사례 전체 목록</a></p>""" % {
            "group": esc(glabel), "title": esc(c["title"]), "tagline": esc(c["tagline"]),
            "bodyhtml": c["body_html"], "point": c["point"],
            "glink": glink, "gnavlabel": esc(gnavlabel),
            "related": related_html,
            "nudge": community_nudge_html(
                "비슷한 상황을 겪고 계신가요? 커뮤니티에 사례를 남겨주시면 같이 살펴봅니다."
            ),
        }
        write("case-%s.html" % c["slug"], shell(
            "case-%s.html" % c["slug"], "%s | Land Master Pro" % c["title"],
            c["tagline"], body_c))


def build_tool_maengji():
    """맹지·접도 요건 1차 판정기 (tool-maengji.html) — 2026-11-14 신설.

    조문 근거는 content_terms2.py 의 'maengji' / 'jeopdo-uimu' laws 목록과 동일하며
    2026-10-14에 국가법령정보센터 원문과 대조한 내용이다. 새 분기를 추가할 때는
    반드시 원문을 다시 대조할 것. 판정 결과는 1차 판단이며 최종 확인은 관할
    지자체 건축과라는 고지를 화면에서 빼지 말 것.
    """
    body = """
    <div class="page-head">
      <span class="term-badge">도구</span>
      <h1>\U0001F6E3 맹지·접도 요건 판정기</h1>
      <p>건축법 제2조 제1항 제11호와 제44조 제1항을 기준으로, 이 땅이 건축이 가능한 접도 요건을 갖췄는지 1차로 가려 봅니다</p>
    </div>
    <div class="doc">
      <div class="intro-box">
        거래 현장에서 \"도로에 붙어 있으니 집을 지을 수 있다\"는 말이 어긋나는 이유는 대체로
        <b>네 가지</b> 중 하나입니다 &mdash; ① 그 길이 건축법상 '도로'가 아니거나,
        ② 너비가 4m에 못 미치거나, ③ 접한 길이가 2m에 못 미치거나,
        ④ 반대로 면 지역이어서 접도 규정 자체가 적용되지 않는 경우입니다.
        아래 다섯 칸을 채우면 어느 경우에 해당하는지와 근거 조문이 함께 나옵니다.
      </div>

      <div class="tool-box">
        <div class="tool-field">
          <label for="tmArea">1. 땅의 소재지 구분</label>
          <select id="tmArea">
            <option value="urban">도시지역 또는 지구단위계획구역 안</option>
            <option value="dong">그 밖의 지역 &mdash; 동(洞) 지역</option>
            <option value="eup">그 밖의 지역 &mdash; 읍(邑) 지역</option>
            <option value="myeon">그 밖의 지역 &mdash; 면(面) 지역</option>
          </select>
          <p class="tool-hint">토지이음의 '지역지구등 지정여부'와 행정구역 명칭으로 확인합니다.</p>
        </div>

        <div class="tool-field">
          <label for="tmRoad">2. 땅에 접한 길의 성격</label>
          <select id="tmRoad">
            <option value="gosi">법령에 따라 고시된 도로 (건축법 제2조 제1항 제11호 가목)</option>
            <option value="gongo">시장·군수·구청장이 위치를 지정·공고한 도로 (같은 호 나목)</option>
            <option value="sasil">사람·차가 다니지만 고시·지정·공고된 적은 없는 길</option>
            <option value="none">접한 길이 없음</option>
          </select>
          <p class="tool-hint">지적도에 '도로'로 그려져 있다는 것만으로는 가목·나목에 해당하지 않습니다. 도로관리대장(건축법 제45조 제3항) 기재 여부로 확인합니다.</p>
        </div>

        <div class="tool-row">
          <div class="tool-field">
            <label for="tmWidth">3. 그 길의 너비 (m)</label>
            <input type="number" id="tmWidth" min="0" step="0.1" placeholder="예: 3.5">
          </div>
          <div class="tool-field">
            <label for="tmFront">4. 땅이 길에 접한 길이 (m)</label>
            <input type="number" id="tmFront" min="0" step="0.1" placeholder="예: 2.5">
          </div>
        </div>

        <div class="tool-row">
          <div class="tool-field">
            <label for="tmFloor">5. 지으려는 건축물의 연면적 (㎡)</label>
            <input type="number" id="tmFloor" min="0" step="1" placeholder="예: 150">
          </div>
          <div class="tool-field tool-check">
            <label><input type="checkbox" id="tmFactory"> 공장입니다</label>
            <p class="tool-hint">연면적 기준이 2,000㎡에서 3,000㎡로 올라갑니다.</p>
          </div>
        </div>

        <button class="btn" id="tmRun" type="button">판정하기</button>
        <div id="tmResult" class="tool-result" hidden></div>
      </div>

      <h2>이 판정기가 보는 조문</h2>
      <div class="table-scroll"><table>
        <thead><tr><th style="width:38%%">조문</th><th>핵심 내용</th></tr></thead>
        <tbody>
        <tr><td><b>건축법 제2조 제1항 제11호</b></td><td>도로 = 너비 4m 이상 + 고시되었거나(가목) 위치를 지정·공고한 것(나목)</td></tr>
        <tr><td><b>건축법 제44조 제1항</b></td><td>대지는 2m 이상이 도로에 접할 것 (단서 3개: 출입 지장 없음·공지·농막)</td></tr>
        <tr><td><b>건축법 시행령 제28조 제2항</b></td><td>연면적 2,000㎡(공장 3,000㎡) 이상은 너비 6m 도로에 4m 이상 접할 것</td></tr>
        <tr><td><b>건축법 시행령 제3조의3</b></td><td>지형 조건·막다른 도로의 예외 너비 (2m / 3m / 6m, 읍·면 지역 4m)</td></tr>
        <tr><td><b>건축법 제45조 제1항</b></td><td>도로 지정은 이해관계인 동의가 원칙, 제2호는 조례로 정한 '사실상의 통로'를 건축위원회 심의로 지정</td></tr>
        <tr><td><b>건축법 제46조 제1항</b></td><td>소요 너비 미달 도로는 중심선에서 1/2 후퇴한 선이 건축선</td></tr>
        <tr><td><b>건축법 제3조 제2항</b></td><td>도시지역·지구단위계획구역 밖이면서 동·읍이 아닌 지역은 제44조~제47조 적용 제외</td></tr>
        </tbody>
      </table></div>
      <p class="note-line">※ 위 조문은 2026-10-14 국가법령정보센터 원문과 대조한 내용입니다.
      이 판정기는 <b>1차 선별용</b>이며, 조례로 달라지는 항목과 현장 조건은 반영하지 않습니다.
      최종 확인은 관할 시·군·구 건축과에서 받으셔야 합니다.</p>

      <p><a class="btn ghost sm" href="guide-doro-maengji.html">도로·맹지 법령 가이드에서 조문 전체 보기 →</a>
      <a class="btn ghost sm" href="stage1.html">S1. 맹지·도로 스테이지에서 실전 퀴즈 풀기 →</a></p>
    </div>
    %(nudge)s
    <div class="ad-slot"></div>""" % {
        "nudge": community_nudge_html(
            "판정 결과가 애매하게 나왔습니까? 커뮤니티에 조건을 남겨주시면 확인 순서를 같이 짚어 드립니다."
        ),
    }
    write("tool-maengji.html", shell(
        "tool-maengji.html",
        "맹지·접도 요건 판정기 — 건축법 제44조 2m·제2조 4m 자동 확인 | Land Master Pro",
        "소재지·도로 성격·너비·접한 길이·연면적을 넣으면 건축법 접도 요건 충족 여부와 근거 조문을 1차로 판정합니다.",
        body, extra_scripts='  <script src="assets/tool-maengji.js" defer></script>\n'))


def build_tool_sallim():
    """대체산림자원조성비 계산기 (tool-sallim.html) — 2026-11-17 신설.

    2026-11-17 측정: 구글 "대체산림자원조성비 계산" 1페이지에 계산기는 2개뿐이고
    하나는 2020년 단가, 나머지 결과도 대부분 2025년도 고시 기준이었다.
    또 개별공시지가 반영비율이 2025년도 고시부터 1000분의 1로 바뀌었는데
    블로그 자료는 여전히 1000분의 10(=1%%)로 적고 있어 가산액이 10배 과대계상된다.
    현행 고시(제2026-16호)와 바뀐 반영비율을 정확히 반영한 계산기가 우리의 자리다.

    모든 수치의 1차 자료 대조 내역은 assets/tool-sallim.js 상단 주석에 있다.
    """
    body = """
    <div class="page-head">
      <span class="term-badge">도구</span>
      <h1>\U0001F333 대체산림자원조성비 계산기</h1>
      <p>2026년 산림청고시 단가로 계산합니다 &mdash; 개별공시지가 가산과 감면 항목까지</p>
    </div>
    <div class="doc">
      <div class="intro-box">
        산지를 전용하려면 땅값과 별도로 <b>대체산림자원조성비</b>를 냅니다.
        금액은 법령이 아니라 <b>매년 산림청장 고시</b>로 정해지기 때문에, 인터넷에 떠도는
        계산 예시는 대개 몇 해 전 단가입니다. 특히 <b>개별공시지가 반영비율이 2025년도
        고시부터 1000분의 1로 바뀌었는데</b>(그 전에는 1000분의 10) 옛 기준으로 계산하면
        가산액이 10배 커집니다. 이 계산기는 <b>%(gosi)s</b> 기준입니다.
      </div>
      %(figure)s

      <div class="tool-box">
        <div class="tool-field">
          <label for="dsKind">1. 산지 구분</label>
          <select id="dsKind">
            <option value="jun">준보전산지 &mdash; 8,340원/㎡</option>
            <option value="bo">보전산지 (임업용·공익용) &mdash; 10,840원/㎡</option>
            <option value="limit">산지전용·일시사용제한지역 &mdash; 16,680원/㎡</option>
          </select>
          <p class="tool-hint">토지이음의 '지역지구등 지정여부'에서 확인합니다. 보전산지는 산지관리법 제4조 제1항 제1호의 임업용산지·공익용산지입니다.</p>
        </div>

        <div class="tool-row">
          <div class="tool-field">
            <label for="dsArea">2. 전용하려는 산지 면적</label>
            <input type="number" id="dsArea" min="0" step="0.1" placeholder="예: 660">
          </div>
          <div class="tool-field">
            <label for="dsUnit">단위</label>
            <select id="dsUnit">
              <option value="m2">제곱미터(㎡)</option>
              <option value="pyeong">평</option>
            </select>
          </div>
        </div>

        <div class="tool-field">
          <label for="dsGongsi">3. 해당 산지의 개별공시지가 (원/㎡)</label>
          <input type="number" id="dsGongsi" min="0" step="1" placeholder="예: 45000 — 모르면 비워 두십시오">
          <p class="tool-hint">이 금액의 <b>1000분의 1</b>이 단위면적당 금액에 더해집니다(상한 8,340원/㎡). 부동산공시가격 알리미에서 확인할 수 있습니다.</p>
        </div>

        <div class="tool-field">
          <label for="dsExempt">4. 감면 대상 (산지관리법 시행령 별표 5)</label>
          <select id="dsExempt"></select>
          <p class="tool-hint" id="dsExemptNote" hidden></p>
        </div>

        <button class="btn" id="dsRun" type="button">계산하기</button>
        <div id="dsResult" class="tool-result" hidden></div>
      </div>

      <h2 id="formula">대체산림자원조성비 계산식 &mdash; 고시 본문 그대로</h2>
      <blockquote>
        부과금액 = 산지전용허가·산지일시사용허가 면적 × 단위면적당 금액<br>
        단위면적당 금액 = 산지별·지역별 단위면적당 산출금액 + 해당 산지 개별공시지가의 1000분의 1<br>
        개별공시지가의 1000분의 1에 해당하는 금액은 최대 8,340원/㎡으로 한정한다.
      </blockquote>
      <p class="note-line">출처: %(gosi)s 「2026년도 대체산림자원조성비 부과기준」(2026. 1. 30. 발령·시행) 고시문 원문.
      근거 법률은 산지관리법 제19조 제8항·제10항, 같은 법 시행령 제24조 제4항입니다.</p>

      <h2 id="rate">2026년 대체산림자원조성비 단가</h2>
      <div class="table-scroll"><table>
        <thead><tr><th>산지 구분</th><th>단위면적당 산출금액</th><th>근거</th></tr></thead>
        <tbody>
        <tr><td><b>준보전산지</b></td><td>8,340 원/㎡</td><td class="law-cell">기준 단가</td></tr>
        <tr><td><b>보전산지</b></td><td>10,840 원/㎡</td><td class="law-cell">시행령 제24조 제4항 — 준보전산지 기준 30%% 가산</td></tr>
        <tr><td><b>산지전용·일시사용제한지역</b></td><td>16,680 원/㎡</td><td class="law-cell">시행령 제24조 제4항 — 100%% 가산</td></tr>
        </tbody>
      </table></div>
      <p class="note-line">가산율로 역산하면 보전산지는 10,842원이 되지만 고시값은 <b>10,840원</b>입니다.
      이 계산기는 역산하지 않고 고시에 적힌 세 값을 그대로 씁니다.</p>

      <h2 id="mistake">가장 많이 틀리는 지점 &mdash; 개별공시지가 반영비율</h2>
      <div class="mistake-box">
        <p class="mistake-claim">"개별공시지가의 1%%를 더한다"</p>
        <p class="mistake-real">2024년도 고시(제2024-12호)까지가 1000분의 10이었고,
        <b>2025년도 고시(제2025-9호)부터 1000분의 1</b>로 바뀌었습니다.
        옛 기준으로 계산하면 가산액이 10배 과대계상됩니다.</p>
      </div>
      <div class="mistake-box">
        <p class="mistake-claim">"작년 단가로 계산하면 된다"</p>
        <p class="mistake-real">단가는 해마다 고시로 바뀝니다. 2025년도는 8,190 / 10,640 / 16,380원,
        2026년도는 8,340 / 10,840 / 16,680원입니다. 납부 시점의 고시를 확인하십시오.</p>
      </div>

      <h2 id="exempt">감면 &mdash; 보전산지와 준보전산지의 비율이 다릅니다</h2>
      <p>감면 대상과 비율은 <b>산지관리법 시행령 [별표 5]</b>에 있습니다(2026. 9. 18. 시행).
      일반 지주가 실제로 해당될 수 있는 항목은 대부분 제3호에 모여 있습니다.</p>
      <div class="table-scroll"><table>
        <thead><tr><th>대상</th><th>보전산지</th><th>준보전산지</th><th>근거</th></tr></thead>
        <tbody>
        <tr><td>농림어업인이 자기 소유 산지에 660㎡ 미만으로 짓는 주택·부대시설</td><td><b>100%%</b></td><td><b>100%%</b></td><td class="law-cell">별표 5 제3호 가목</td></tr>
        <tr><td>농림어업인등의 축사·온실·버섯재배시설·양어장</td><td><b>100%%</b></td><td><b>100%%</b></td><td class="law-cell">별표 5 제3호 마목</td></tr>
        <tr><td>초지법에 따라 조성된 초지</td><td>50%%</td><td><b>100%%</b></td><td class="law-cell">별표 5 제3호 아목</td></tr>
        <tr><td>비영리법인의 사회복지시설</td><td>0%%</td><td><b>100%%</b></td><td class="law-cell">별표 5 제3호 카목</td></tr>
        <tr><td>공공주택 특별법상 임대주택</td><td>0%%</td><td><b>100%%</b></td><td class="law-cell">별표 5 제3호 타목</td></tr>
        <tr><td>청소년수련시설</td><td>50%%</td><td>50%%</td><td class="law-cell">별표 5 제3호 하목</td></tr>
        </tbody>
      </table></div>
      <p class="note-line">표의 <b>0%%</b>는 '면제'가 아니라 <b>감면이 없어 전액 부과</b>된다는 뜻입니다.
      '농림어업인이 설치하는 주택'은 농림어업을 직접 경영하면서 실제 거주하기 위한 것이어야 하고,
      부대시설은 창고·축사·차고·화장실·탈곡장·퇴비저장시설을 말합니다(별표 5 비고 3).
      위 표는 전체 목록이 아니며, 국가·지자체 공용시설과 산업단지 등은 제1호·제2호에 따로 있습니다.</p>

      <p><a class="btn ghost sm" href="guide-sanji-nongji.html">산지·농지 법령 가이드에서 전용허가 기준 보기 \u2192</a>
      <a class="btn ghost sm" href="tool-maengji.html">맹지·접도 요건 판정기 \u2192</a></p>
    </div>
    %(nudge)s
    <div class="ad-slot"></div>%(updated)s""" % {
        "gosi": "산림청고시 제2026-16호",
        "figure": figure_html("sallim-gyesan"),
        "updated": updated_line("tool-sallim.html"),
        "nudge": community_nudge_html(
            "계산 결과가 예상과 많이 다릅니까? 산지 구분과 면적을 커뮤니티에 남겨주시면 같이 짚어 드립니다."
        ),
    }
    write("tool-sallim.html", shell(
        "tool-sallim.html",
        "대체산림자원조성비 계산기 \u2014 2026년 고시 단가·감면 반영 | Land Master Pro",
        "2026년 산림청고시 제2026-16호 단가(준보전 8,340원·보전 10,840원)와 개별공시지가 1000분의 1 가산, 시행령 별표 5 감면까지 반영해 대체산림자원조성비를 계산합니다.",
        body, extra_scripts='  <script src="assets/tool-sallim.js" defer></script>\n'))


def build_tool_nongji():
    """농지보전부담금 계산기 (tool-nongji.html) — 2026-11-17 신설.

    2026-11-17 측정: 구글 "농지보전부담금 계산" 1페이지는 지역언론·법령DB·
    농민신문·텍스트 해설로 채워져 있고 작동하는 계산기가 0개였다.
    공식 계산기와 타사 계산기는 존재하지만 이 질의의 1페이지에 잡히지 않는다.
    산지(대체산림자원조성비) 계산기와 쌍을 이루므로 구축비용이 거의 없다.

    모든 수치의 1차 자료 대조 내역은 assets/tool-nongji.js 상단 주석에 있다.
    감면율은 별표 2가 시설별로 수십 항목이라 코드에 넣지 않고 직접 입력받는다 —
    잘못 옮기면 금액이 통째로 틀리기 때문이다.
    """
    body = """
    <div class="page-head">
      <span class="term-badge">도구</span>
      <h1>\U0001F33E 농지보전부담금 계산기</h1>
      <p>개별공시지가 &times; 비율로 계산합니다 &mdash; 농업진흥지역 안 30%%, 밖 20%%, 상한 ㎡당 5만원</p>
    </div>
    <div class="doc">
      <div class="intro-box">
        농지를 다른 용도로 쓰려면 <b>농지보전부담금</b>을 냅니다.
        산지의 대체산림자원조성비와 자주 헷갈리는데 <b>계산 방식이 전혀 다릅니다</b> &mdash;
        산지는 산림청이 해마다 고시하는 단가를 쓰고, 농지는 <b>그 땅의 개별공시지가에
        비율을 곱합니다</b>. 그래서 농지는 공시지가를 모르면 금액이 나오지 않습니다.
      </div>

      <div class="tool-box">
        <div class="tool-field">
          <label for="njZone">1. 농업진흥지역 여부</label>
          <select id="njZone">
            <option value="in">농업진흥지역 <b>안</b>의 농지 &mdash; 공시지가의 30%%</option>
            <option value="out">농업진흥지역 <b>밖</b>의 농지 &mdash; 공시지가의 20%%</option>
          </select>
          <p class="tool-hint">토지이음의 '다른 법령 등에 따른 지역·지구'에서 농업진흥구역·농업보호구역 표기를 확인합니다.</p>
        </div>

        <div class="tool-row">
          <div class="tool-field">
            <label for="njArea">2. 전용하려는 농지 면적</label>
            <input type="number" id="njArea" min="0" step="0.1" placeholder="예: 500">
          </div>
          <div class="tool-field">
            <label for="njUnit">단위</label>
            <select id="njUnit">
              <option value="m2">제곱미터(㎡)</option>
              <option value="pyeong">평</option>
            </select>
          </div>
        </div>

        <div class="tool-field">
          <label for="njGongsi">3. 해당 농지의 개별공시지가 (원/㎡)</label>
          <input type="number" id="njGongsi" min="0" step="1" placeholder="예: 120000">
          <p class="tool-hint">부동산공시가격 알리미 또는 시·군·구에서 확인합니다. <b>부과기준일 현재 가장 최근에 공시된</b> 가격이 적용됩니다(시행령 제53조 제1항).</p>
        </div>

        <div class="tool-field">
          <label for="njCut">4. 감면율 (%%) &mdash; 시행령 [별표 2]에서 확인한 값</label>
          <input type="number" id="njCut" min="0" max="100" step="1" placeholder="해당 없으면 0 또는 비워 두십시오">
          <p class="tool-hint">감면 대상과 비율은 시설별로 <b>0%% / 50%% / 100%%</b>로 갈립니다. 항목이 수십 개라 이 계산기는 추정하지 않고 직접 입력받습니다 &mdash;
          <a href="https://www.law.go.kr/LSW/lsSc.do?menuId=1&amp;query=%%EB%%86%%8D%%EC%%A7%%80%%EB%%B2%%95+%%EC%%8B%%9C%%ED%%96%%89%%EB%%A0%%B9" target="_blank" rel="noopener">국가법령정보센터에서 농지법 시행령 별표 2 확인 →</a></p>
        </div>

        <button class="btn" id="njRun" type="button">계산하기</button>
        <div id="njResult" class="tool-result" hidden></div>
      </div>

      <h2 id="formula">농지보전부담금 계산식 &mdash; 조문 그대로</h2>
      <blockquote>
        농지보전부담금의 제곱미터당 금액은 &hellip; 부과기준일 현재 가장 최근에 공시된
        해당 농지의 <b>개별공시지가</b>에 다음 각 호의 구분에 따른 비율을 곱한 금액으로 한다.<br>
        1. 농업진흥지역의 농지: <b>100분의 30</b><br>
        2. 농업진흥지역 밖의 농지: <b>100분의 20</b>
      </blockquote>
      <p class="note-line">농지법 시행령 제53조 제1항 (시행 2026. 9. 18.).
      같은 조 제2항에 따라 ㎡당 금액이 농림축산식품부령으로 정하는 금액을 넘으면 그 금액으로 하고,
      시행규칙은 그 상한을 <b>5만원</b>으로 정하고 있습니다(공포 2026. 9. 22.).</p>

      <h2 id="vs">농지보전부담금과 대체산림자원조성비는 다릅니다</h2>
      <div class="table-scroll"><table>
        <thead><tr><th>구분</th><th>농지보전부담금</th><th>대체산림자원조성비</th></tr></thead>
        <tbody>
        <tr><td><b>대상</b></td><td>농지(전·답·과수원 등)</td><td>산지(임야)</td></tr>
        <tr><td><b>㎡당 금액</b></td><td>개별공시지가 &times; 30%% 또는 20%%</td><td>산림청 고시 단가 (2026년 8,340 / 10,840 / 16,680원)</td></tr>
        <tr><td><b>공시지가 반영</b></td><td>금액의 <b>기준 자체</b></td><td>고시 단가에 <b>1000분의 1</b>만 가산</td></tr>
        <tr><td><b>상한</b></td><td>㎡당 5만원</td><td>가산액만 8,340원 상한</td></tr>
        <tr><td><b>근거</b></td><td class="law-cell">농지법 제38조 · 시행령 제53조</td><td class="law-cell">산지관리법 제19조 · 산림청고시</td></tr>
        </tbody>
      </table></div>
      <p><a class="btn ghost sm" href="tool-sallim.html">대체산림자원조성비 계산기 \u2192</a>
      <a class="btn ghost sm" href="guide-sanji-nongji.html">산지·농지 법령 가이드 \u2192</a></p>
    </div>
    %(nudge)s
    <div class="ad-slot"></div>%(updated)s""" % {
        "updated": updated_line("tool-nongji.html"),
        "nudge": community_nudge_html(
            "농업진흥지역 여부나 공시지가 확인이 막히면 커뮤니티에 남겨주십시오."
        ),
    }
    write("tool-nongji.html", shell(
        "tool-nongji.html",
        "농지보전부담금 계산기 \u2014 공시지가 30%·20% 적용, 상한 5만원 | Land Master Pro",
        "농지법 시행령 제53조에 따라 개별공시지가의 30%(농업진흥지역 안)·20%(밖)로 농지보전부담금을 계산합니다. ㎡당 상한 5만원과 감면율까지 반영합니다.",
        body, extra_scripts='  <script src="assets/tool-nongji.js" defer></script>\n'))


def build_notices():
    body = """
    <div class="page-head">
      <h1>📡 공공 개발 고시·공고 와처</h1>
      <p>경기북부 지자체·LH의 개발 관련 고시·공고 모음</p>
    </div>
    <div class="intro-box">
      토지 투자의 가장 확실한 정보원은 소문이 아니라 <b>지자체 고시·공고 원문</b>입니다.
      보상계획 열람 공고, 도시관리계획 변경, 도로 개설, 산업단지 지정이 모두 여기서 먼저 공개됩니다.
      아래 목록은 자동 수집기(GitHub Actions, 하루 1회)로 갱신되도록 설계되어 있으며,
      수집기 설정 전에는 각 기관의 공식 게시판 바로가기가 표시됩니다.
    </div>
    <p class="update-line" id="noticeUpdated"></p>
    <div class="filter-row" id="noticeFilters"></div>
    <div id="noticeList"></div>
    <div class="ad-slot"></div>
    <div class="card">
      <h3>공고 읽는 법 3줄 요약</h3>
      <p style="font-size:0.98em;">
        ① 제목에서 '보상계획 열람', '지형도면 고시', '실시계획 인가'가 보이면 사업이 확정 단계라는 뜻입니다.
        ② 공람·열람 공고에는 이의 제기 기한이 있습니다 — 내 땅이 포함됐다면 기한 관리가 전부입니다(Stage 5 참고).
        ③ '주민 의견 청취', '전략환경영향평가' 단계는 아직 바뀔 수 있는 구상 단계입니다. 단계를 구분해 읽으세요.
      </p>
    </div>
    %(nudge)s
    <script type="application/json" id="seedNotices">%(seed)s</script>""" % {
        "seed": json.dumps(SEED_NOTICES, ensure_ascii=False),
        "nudge": community_nudge_html("관심 있는 공고에 대해 다른 사람들과 이야기 나누고 싶다면 커뮤니티를 이용해보세요."),
    }
    write("notices.html", shell(
        "notices.html", "공공 개발 고시·공고 와처 | Land Master Pro",
        "남양주·의정부·양주·동두천·포천·연천과 LH의 개발 관련 고시·공고를 한 곳에서 확인하세요.",
        body, extra_scripts='  <script src="assets/notices.js" defer></script>\n',
        extra_head='  <meta name="robots" content="noindex,follow">\n'))
    # 초기 JSON 파일
    os.makedirs(os.path.join(OUT, "data"), exist_ok=True)
    with open(os.path.join(OUT, "data", "notices.json"), "w", encoding="utf-8") as f:
        json.dump(SEED_NOTICES, f, ensure_ascii=False, indent=2)


# ---------------------------------------------------------------- 토지이음 가이드
def build_guide():
    body = """
    <div class="page-head">
      <h1>🌐 토지이음(eum.go.kr) 완벽 활용 가이드</h1>
      <p>토지 실사의 시작이자 끝 — 국토교통부 공식 토지 정보 포털 사용법</p>
    </div>
    <div class="doc">
      <div class="intro-box">
        토지이음은 국토교통부가 운영하는 무료 공공 포털로, 지번 하나만 알면 그 땅에 걸린
        <b>모든 공법상 규제</b>를 열람할 수 있습니다. 등기부등본이 '누구의 땅인가'를 알려준다면,
        토지이음은 '무엇을 할 수 있는 땅인가'를 알려줍니다. 아래 순서대로 따라 하면 10분 안에 1차 실사가 끝납니다.
      </div>

      <h2>1단계. 지번 조회 — 토지이용계획 열람</h2>
      <p><a href="https://www.eum.go.kr" target="_blank" rel="noopener">토지이음 접속</a> → 메인 검색창에
      주소(지번)를 입력합니다. 도로명주소가 아닌 <b>지번 주소</b>(OO리 123-4) 기준입니다.
      결과 화면에서 소재지·지목·면적이 내가 검토 중인 물건과 일치하는지 먼저 대조하세요.
      한 글자라도 다르면 옆 필지를 보고 있는 것입니다.</p>

      <h2>2단계. '지역지구등 지정여부' — 가장 중요한 두 줄</h2>
      <p>화면 중앙의 지정 내역이 실사의 심장입니다. 두 줄로 나뉩니다.</p>
      <ul>
        <li><b>「국토의 계획 및 이용에 관한 법률」에 따른 지역·지구</b>: 용도지역(계획관리, 자연녹지…),
        용도지구, 용도구역이 표시됩니다. 건폐율·용적률·허용 용도의 기본 틀입니다. (Stage 3 참고)</li>
        <li><b>다른 법령 등에 따른 지역·지구</b>: 농업진흥구역(농지법), 보전산지(산지관리법),
        개발제한구역, 군사기지 및 군사시설보호구역, 상수원보호, 문화재보호, 가축사육제한 등
        개별법 규제가 모두 이 줄에 나옵니다. <b>경기북부에서는 군사시설 관련 표기를 반드시 확인</b>하세요. (Stage 4-5 관문 참고)</li>
      </ul>

      <h2>3단계. 행위제한 내용 조회</h2>
      <p>지정 내역의 각 항목을 클릭하거나 '행위제한내용' 탭으로 이동하면, 해당 지역·지구에서
      무엇을 지을 수 있고 없는지 법령 원문 기준으로 조회됩니다.
      '건축할 수 있는 건축물' 목록에 내 목적(단독주택, 창고, 음식점 등)이 있는지 확인하는 것이
      이 단계의 목표입니다. 조례 위임 사항은 시·군 조례까지 열어봐야 최종 확정됩니다.</p>

      <h2>4단계. 확인도면 읽기</h2>
      <p>화면 아래 확인도면에서 ① 내 필지의 모양(맹지 여부, 도로 접면), ② 색깔로 표시된 용도지역 경계,
      ③ 인접 필지의 지목을 봅니다. 필지 일부에만 다른 규제가 걸린 경우(선형 규제 — 도로예정선,
      하천구역)도 도면에서만 보입니다. 축척을 확대해 경계선이 필지를 가로지르는지 확인하세요.</p>

      <h2>5단계. 함께 쓰는 무료 공공 서비스</h2>
      <div class="table-scroll"><table>
        <tr><th>서비스</th><th>용도</th></tr>
        <tr><td><a href="https://rt.molit.go.kr" target="_blank" rel="noopener">국토부 실거래가 공개시스템</a></td><td>주변 토지 실거래 가격 확인 — 호가가 아닌 실제 성사 가격</td></tr>
        <tr><td><a href="https://seereal.lh.or.kr" target="_blank" rel="noopener">LH 씨:리얼(SEE:REAL)</a></td><td>토지 종합 정보, 개발사업 정보 지도 열람</td></tr>
        <tr><td><a href="https://gis.kofpi.or.kr" target="_blank" rel="noopener">임업정보 다드림</a></td><td>임야의 경사도·표고·입목 정보 분석 (Stage 2 필수 도구)</td></tr>
        <tr><td><a href="https://map.ngii.go.kr" target="_blank" rel="noopener">국토정보플랫폼</a></td><td>연도별 항공사진 — 현황도로·분묘·성토 이력 추적</td></tr>
        <tr><td><a href="https://www.gov.kr" target="_blank" rel="noopener">정부24</a></td><td>토지(임야)대장, 지적도 등본 발급</td></tr>
        <tr><td><a href="https://www.iros.go.kr" target="_blank" rel="noopener">인터넷등기소</a></td><td>등기사항전부증명서 열람·발급 (Stage 4 참고)</td></tr>
      </table></div>

      <h2>실전 체크 순서 요약</h2>
      <p>① 토지이음에서 용도지역 + 다른 법령 규제 확인 → ② 행위제한에서 목적 건축물 가능 여부 →
      ③ 도면에서 도로 접면·규제선 → ④ 실거래가로 가격 검증 → ⑤ 등기부로 권리관계 →
      ⑥ 지자체 담당 부서 유선 확인. 이 여섯 단계를 거치기 전에는 계약금을 보내지 않는 것,
      그것이 이 사이트가 가르치는 단 하나의 원칙입니다.</p>
    </div>
    %s
    <div class="ad-slot"></div>""" % book_promo_html()
    write("guide.html", shell(
        "guide.html", "토지이음 완벽 활용 가이드 | Land Master Pro",
        "국토부 토지이음(eum.go.kr)으로 용도지역·행위제한·규제를 10분 만에 확인하는 실무 순서를 단계별로 안내합니다.",
        body))


# ---------------------------------------------------------------- 커뮤니티
def build_community():
    body = """
    <div class="page-head">
      <h1>💬 토지 마스터 라운지</h1>
      <p>회원 전용 커뮤니티 — 투자 고민, 임장 후기, 서류 분석 질문</p>
    </div>

    <div id="setupPanel" class="setup-note hidden">
      게시판을 불러오지 못했습니다. 잠시 후 다시 시도해 주세요.
    </div>

    <div id="communityApp" class="hidden">
      <div class="auth-bar">
        <div id="authForms">
          <input class="field" type="email" id="authEmail" placeholder="이메일" style="max-width:220px; display:inline-block; margin-right:6px;">
          <input class="field" type="password" id="authPw" placeholder="비밀번호 (6자 이상)" style="max-width:180px; display:inline-block; margin-right:6px;">
          <button class="btn sm" id="btnLogin">로그인</button>
          <button class="btn ghost sm" id="btnSignup">회원가입</button>
        </div>
        <div id="authInfo" class="hidden">
          <span class="who" id="whoAmI"></span>
          <button class="btn ghost sm" id="btnLogout" style="margin-left:10px;">로그아웃</button>
        </div>
      </div>
      <p class="msg" id="commMsg"></p>

      <div id="composeBar" class="hidden">
        <a class="btn" id="btnGoWrite" href="#write">✍️ 새 글 쓰기</a>
      </div>

      <div id="writeBox" class="card hidden">
        <a class="post-back" href="#">← 목록으로</a>
        <h3>새 글 쓰기</h3>
        <input type="text" class="field" id="postTitle" maxlength="120" placeholder="제목을 입력하세요">
        <div class="editor-wrap">
          <div id="postEditor" data-placeholder="투자 고민, 임장 후기, 서류 분석 질문을 자유롭게 남겨주세요. (개인정보·매물 광고·비방 글은 삭제될 수 있습니다)"></div>
        </div>
        <button class="btn" id="btnPost" style="margin-top:10px;">💬 글 등록</button>
      </div>

      <div id="postList"></div>
    </div>

    <div class="card">
      <h3>커뮤니티 이용 안내</h3>
      <p style="font-size:0.98em;">
        글과 댓글 작성은 회원(이메일 가입)만 가능합니다. 작성자 표시는 이메일 앞 3자리만 공개됩니다.
        지번·연락처 등 개인정보, 특정 매물의 광고·알선, 근거 없는 개발 소문 유포는 예고 없이 삭제됩니다.
        본 커뮤니티의 게시글은 회원 개인의 의견이며 사이트의 공식 견해가 아닙니다.
      </p>
      <p><a class="btn ghost sm" href="community-archive.html">🗂 지난 글 검색용 목록 보기 →</a></p>
    </div>"""
    write("community.html", shell(
        "community.html", "토지 마스터 라운지 (커뮤니티) | Land Master Pro",
        "경기북부 토지 투자자들의 회원제 커뮤니티. 투자 고민과 임장 후기, 서류 분석 질문을 나눕니다.",
        body,
        extra_head='  <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/quill/1.3.6/quill.snow.min.css">\n',
        extra_scripts=(
            '  <script src="https://cdnjs.cloudflare.com/ajax/libs/quill/1.3.6/quill.min.js"></script>\n'
            '  <script src="https://cdn.jsdelivr.net/npm/quill-blot-formatter@1/dist/quill-blot-formatter.min.js"></script>\n'
            '  <script src="https://cdnjs.cloudflare.com/ajax/libs/dompurify/3.1.6/purify.min.js"></script>\n'
            '  <script src="assets/community.js" defer></script>\n'
        )))


# ---------------------------------------------------------------- 커뮤니티 지난 글 (초기 자리표시자)
def build_community_archive_placeholder():
    """crawler/collect_community_posts.py가 실제 내용으로 덮어쓰기 전까지의 자리표시자.
    이 함수로 만든 파일이 배포된 뒤 자동 수집기가 첫 실행되면 실제 글 목록으로 교체된다."""
    body = """
    <div class="page-head">
      <h1>🗂 커뮤니티 지난 글</h1>
    </div>
    <div class="card">
      <p>자동 수집기가 아직 실행되지 않았습니다. 곧(몇 시간 내) 커뮤니티에 등록된 글들이 여기에 자동으로 정리됩니다.</p>
      <p><a class="btn ghost sm" href="community.html">💬 커뮤니티에서 직접 확인하기 →</a></p>
    </div>"""
    write("community-archive.html", shell(
        "community-archive.html", "커뮤니티 지난 글 | Land Master Pro",
        "커뮤니티에 올라온 글을 모아 둔 목록입니다.", body,
        extra_head='  <meta name="robots" content="noindex,follow">\n'))


# ---------------------------------------------------------------- 소개 / 개인정보
def build_about():
    body = """
    <div class="page-head">
      <h1>사이트 소개 · 문의</h1>
      <p>Land Master Pro는 어떤 사이트인가요</p>
    </div>
    <div class="doc">
      <h2>무엇을 하는 곳인가</h2>
      <p>Land Master Pro는 경기북부(남양주·구리·의정부·양주·동두천·포천·연천 등) 토지에 관심 있는
      일반 투자자를 위한 <b>무료 학습·정보 사이트</b>입니다. 세 가지를 제공합니다.</p>
      <ul>
        <li><b>실전 학습 아카데미</b>: 맹지·도로, 임야·농지, 용도지역, 권리분석, 토지보상 — 5개 스테이지
        25개 관문을 퀴즈 게임 방식으로 학습합니다.</li>
        <li><b>용어사전·실전 사례</b>: 토지 투자에서 막히는 용어와 실제 상황별 확인 순서를 근거 법령과 함께 정리합니다.</li>
        <li><b>커뮤니티</b>: 회원 간 투자 고민과 임장 후기를 나누는 공간입니다.</li>
      </ul>
      <h2>누가 만들었나</h2>
      <p>버스운수업 인사·노무 분야에서 30년 가까이 일하며 행정 서류와 법령·조례를 읽어 온 실무자가
      운영합니다. 토지 공부를 하며 '공공 정보는 다 공개되어 있는데 읽는 법을 가르쳐 주는 곳이 없다'는
      문제의식으로 이 사이트를 만들었습니다.</p>
      <h2>면책 고지</h2>
      <p>본 사이트의 모든 콘텐츠는 일반적인 정보 제공 목적이며 법률·세무·투자 자문이 아닙니다.
      법령·조례·판례·세율은 개정될 수 있고, 같은 규제도 지자체별 기준이 다릅니다.
      실제 거래·개발 행위 전에는 반드시 관할 기관 및 전문가(변호사, 세무사, 감정평가사, 토목설계사무소 등)의
      확인을 받으시기 바랍니다. 본 사이트는 콘텐츠 이용으로 발생한 손해에 대해 책임을 지지 않습니다.</p>
      <h2>문의</h2>
      <p>콘텐츠 오류 제보, 제휴 문의: <a href="mailto:%(mail)s">%(mail)s</a></p>
    </div>"""
    body = body % {"mail": CONTACT_EMAIL}
    write("about.html", shell(
        "about.html", "사이트 소개·문의 | Land Master Pro",
        "경기북부 토지 투자 학습 사이트 Land Master Pro의 소개와 운영 원칙, 면책 고지, 문의처 안내.",
        body))


def build_privacy():
    body = """
    <div class="page-head">
      <h1>개인정보처리방침</h1>
      <p>시행일: 2026-08-27</p>
    </div>
    <div class="doc">
      <p>Land Master Pro(이하 '사이트')는 이용자의 개인정보를 중요시하며, 관련 법령을 준수합니다.</p>
      <h2>1. 수집하는 개인정보와 목적</h2>
      <ul>
        <li><b>커뮤니티 회원가입</b>: 이메일 주소, 비밀번호(암호화 저장) — 회원제 게시판 운영, 본인 확인 목적.</li>
        <li><b>학습 진행 데이터</b>: 퀴즈 진행도·XP는 서버로 전송되지 않고 이용자의 브라우저(localStorage)에만 저장됩니다.</li>
      </ul>
      <h2>2. 보유 및 이용 기간</h2>
      <p>회원 탈퇴 요청 시 지체 없이 파기합니다. 탈퇴는 문의 이메일로 요청할 수 있습니다.</p>
      <h2>3. 제3자 제공 및 처리 위탁</h2>
      <p>수집한 개인정보를 제3자에게 판매·제공하지 않습니다. 회원 데이터 보관은 데이터베이스 서비스
      (Supabase Inc.)에 위탁 처리될 수 있습니다.</p>
      <h2>4. 쿠키 및 광고</h2>
      <p>본 사이트는 Google AdSense 광고를 게재할 수 있습니다. Google을 포함한 제3자 광고 사업자는
      쿠키를 사용하여 이용자의 이전 방문 기록에 기반한 광고를 게재합니다.
      이용자는 <a href="https://adssettings.google.com" target="_blank" rel="noopener">Google 광고 설정</a>에서
      맞춤 광고를 비활성화할 수 있으며, <a href="https://www.aboutads.info" target="_blank" rel="noopener">aboutads.info</a>에서
      제3자 광고 사업자의 쿠키 사용을 관리할 수 있습니다.</p>
      <h2>5. 이용자의 권리</h2>
      <p>이용자는 언제든지 자신의 개인정보 열람·정정·삭제를 요청할 수 있습니다.</p>
      <h2>6. 문의처</h2>
      <p>개인정보 관련 문의: <a href="mailto:%(mail)s">%(mail)s</a></p>
      <p style="color:var(--muted); font-size:0.85em;">본 방침은 법령·서비스 변경에 따라 개정될 수 있으며, 개정 시 본 페이지에 게시합니다.</p>
    </div>"""
    body = body % {"mail": CONTACT_EMAIL}
    write("privacy.html", shell(
        "privacy.html", "개인정보처리방침 | Land Master Pro",
        "Land Master Pro의 개인정보 수집·이용, 쿠키 및 광고, 이용자 권리에 대한 안내입니다.",
        body))


# ---------------------------------------------------------------- 부속 파일
def static_pages():
    """빌드 시점에 항상 존재하는 고정 페이지 목록 (사이트맵의 기반).
    커뮤니티 글처럼 런타임에 생기는 페이지는 crawler/collect_community_posts.py가
    이 목록 위에 자기 몫을 더해서 sitemap.xml을 다시 쓴다(6시간 주기 자동 실행) —
    그래서 이 함수를 수동으로 다시 실행해도(=build_site.py 재실행) 커뮤니티 글 항목은
    다음 자동 실행 때 스스로 복구된다."""
    pages = ["index.html", "stage1.html", "stage2.html", "stage3.html", "stage4.html",
             "stage5.html", "glossary.html", "tool-maengji.html", "tool-sallim.html", "tool-nongji.html", "guide.html",
             "community.html", "about.html", "privacy.html"]
    pages += ["cases.html"] + ["case-%s.html" % c["slug"] for c in CASES]
    # 주제별 심층 가이드 (2026-11-14). 용어 상세 개별 페이지는 여기서 빠졌다 —
    # 구글이 17/18을 색인 거부해 가이드로 통합했기 때문(content_guides.py 참고).
    # 빼면 6시간 주기 자동 갱신에서 사이트맵이 지워지므로 반드시 유지할 것.
    pages += ["guide-%s.html" % g["slug"] for g in GUIDES]
    if LAND:
        pages.append("imjang-note.html")
    return pages


def build_misc():
    pages = static_pages()
    sm = ['<?xml version="1.0" encoding="UTF-8"?>',
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for p in pages:
        sm.append("  <url><loc>%s/%s</loc></url>" % (SITE_URL, p))
    sm.append("</urlset>")
    write("sitemap.xml", "\n".join(sm))
    write("robots.txt", "User-agent: *\nAllow: /\nSitemap: %s/sitemap.xml\n" % SITE_URL)
    write("CNAME", SITE_URL.split("//", 1)[-1] + "\n")


def build_land_extras():
    """land.free336.com 전용: 토지 경매 임장 노트 설명 페이지 + 다운로드 파일."""
    import shutil
    src = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_land_extras")
    import subprocess, sys
    dd = os.path.join(OUT, "downloads")
    os.makedirs(dd, exist_ok=True)
    subprocess.check_call([sys.executable, os.path.join(src, "sign.py"),
        os.path.join(src, "toji-auction-imjang-note.html"), os.path.join(dd, "toji-auction-imjang-note.html")])
    for fn in ("toji-auction-imjang-note.xlsx", "toji-auction-imjang-note-manual.pdf"):
        shutil.copyfile(os.path.join(src, fn), os.path.join(dd, fn))
    print("  ✔ downloads/ (html signed, xlsx, manual pdf)")
    body = """
    <div class="page-head">
      <span class="term-badge">무료 자료</span>
      <h1>📥 토지 경매 임장 노트</h1>
      <p>서류 확인 → 현장 확인 → 위험 신호 → 취득원가·세전 수익 계산 → 입찰 판단까지, 물건 하나를 한 장으로 정리하는 기록 도구입니다.</p>
    </div>
    <div class="doc">
      <div class="trap-box"><b>받기:</b>
        <a class="btn sm" href="downloads/toji-auction-imjang-note.html" download="토지경매_임장노트.html">⬇ 임장 노트 (HTML · 인쇄/휴대폰용)</a>
        <a class="btn ghost sm" href="downloads/toji-auction-imjang-note.xlsx" download="토지경매_임장노트_누적.xlsx">⬇ 누적 보관용 엑셀</a>
        <a class="btn ghost sm" href="downloads/toji-auction-imjang-note-manual.pdf" download="토지경매_임장노트_사용설명서.pdf">⬇ 사용설명서 (PDF)</a>
        <a class="btn ghost sm" href="downloads/toji-auction-imjang-note.html" target="_blank" rel="noopener">지금 바로 열어보기</a>
      </div>

      <h2>이 노트로 무엇을 하나</h2>
      <p>토지 경매는 주택보다 확인할 것이 많고 현장마다 조건이 다릅니다. 도로에 접했는지, 농지라면 농지취득자격증명(농취증)을 받을 수 있는지, 분묘나 지상물이 있는지 같은 항목을 물건마다 같은 순서로 확인하지 않으면 입찰 직전에 빠뜨리기 쉽습니다. 이 노트는 확인 항목을 <b>서류 → 현장 → 위험 신호</b> 순서로 나눠 두고, 마지막에 입찰 예정가로 총 취득원가와 세전 수익을 계산해 입찰 여부를 판단하게 만든 기록 양식입니다.</p>

      <h2>사용 순서</h2>
      <ol>
        <li><b>물건 기본정보 입력</b> — 사건번호, 소재지, 면적, 감정가, 최저매각가격, 입찰 예정가를 적습니다. 입찰가가 감정가의 몇 %인지, 평당 얼마인지 자동으로 보여 줍니다.</li>
        <li><b>서류 확인(현장 가기 전)</b> — 등기사항전부증명서, 토지이용계획확인서, 지적도, 토지대장, 매각물건명세서를 보고 항목을 체크합니다. 농지는 농취증 발급 가능 여부를 관할 읍·면·동에 먼저 문의합니다.</li>
        <li><b>현장 확인</b> — 진입도로, 경계, 분묘, 지상물, 점유자, 지형·배수, 전기·상수도 인입 거리를 확인하고 항목별 메모 칸에 사진 번호나 특이사항을 적습니다.</li>
        <li><b>위험 신호 체크</b> — 법정지상권 성립 여지, 분묘기지권 가능성, 유치권 신고, 맹지 등 해당되는 것을 체크하면 상단에 건수가 표시됩니다. 체크가 많을수록 낙찰 후 기간·비용이 늘 수 있는 물건입니다.</li>
        <li><b>취득비용·수익 계산</b> — 입찰 예정가를 기준으로 취득세 등 세금과 법무·명도·개발비·대출이자를 더해 총 취득원가를 구하고, 목표 매도가를 넣어 세전 차익과 수익률을 봅니다.</li>
        <li><b>판단 기록</b> — 입찰·매입·보류·패스를 고르고 근거와 지자체 문의 내용을 메모합니다. 나중에 같은 물건이 다시 나왔을 때 그대로 꺼내 볼 수 있습니다.</li>
      </ol>

      <h2>계산에 쓰는 세율 (확인된 항목만 자동 계산)</h2>
      <table>
        <thead><tr><th>구분</th><th>취득세</th><th>농어촌특별세</th><th>지방교육세</th><th>합계</th></tr></thead>
        <tbody>
          <tr><td>농지 유상취득</td><td>3%</td><td>0.2%</td><td>0.2%</td><td>3.4%</td></tr>
          <tr><td>농지 외 토지(임야·대지·잡종지 등)</td><td>4%</td><td>0.2%</td><td>0.4%</td><td>4.6%</td></tr>
        </tbody>
      </table>
      <p>취득세 표준세율은 지방세법 제11조 제1항 제7호(농지 3%, 농지 외 4%)를 기준으로 했고, 농어촌특별세는 0.2%, 지방교육세는 (표준세율 − 2%)의 20%로 계산했습니다. 세금은 10원 미만을 버립니다. 예를 들어 농지 외 토지를 1억 원에 낙찰받으면 취득세 4,000,000원, 농어촌특별세 200,000원, 지방교육세 400,000원으로 세금만 합계 4,600,000원입니다. 여기에 법무사 비용, 명도·철거비, 개발비, 대출이자를 더해야 실제 취득원가가 됩니다.</p>
      <p><b>자동 계산하지 않는 것:</b> 자경농지 등 취득세 감면은 요건이 사람마다 달라 직접 입력 칸으로 처리했습니다. 양도소득세(비사업용 토지 중과 포함)는 반영하지 않은 <b>세전</b> 수익이며, 중개보수율과 법무사 비용은 사안별로 달라 직접 입력합니다. 세율은 개정될 수 있으니 입찰 전 위택스·관할 지자체 또는 세무사에게 확인하세요.</p>

      <h2>현장에서 꼭 남겨 두는 사진</h2>
      <ul>
        <li>도로에서 대상 토지로 들어가는 진입로 전경(도로 폭이 보이게)</li>
        <li>경계 말뚝·담장·밭두렁 등 경계 표시와 인접 필지와의 관계</li>
        <li>분묘, 건물, 비닐하우스, 컨테이너, 쌓인 폐기물 등 지상물 전부</li>
        <li>전신주·상수도 계량기 위치(인입 거리 가늠용)</li>
        <li>비 온 뒤 물이 고이거나 흘러가는 흔적</li>
      </ul>

      <h2>이 노트와 함께 보면 좋은 글</h2>
      <ul>
        <li><a href="case-toji-imjang-checklist.html">토지 임장 체크리스트 해설</a></li>
        <li><a href="case-nongji-chwideuk-jagyeok-jeungmyeong.html">농지취득자격증명(농취증) 확인</a></li>
        <li><a href="case-gyeongmae-doro-suyong.html">경매 토지의 도로 수용 여부</a></li>
        <li><a href="case-hyeonhwang-doro-maengji.html">현황도로와 맹지 판단</a></li>
        <li><a href="case-jisanggwon-beopjeong-jisanggwon.html">지상권·법정지상권</a></li>
        <li><a href="glossary-maengji.html">용어: 맹지</a></li>
      </ul>

      <h2>자주 묻는 질문</h2>
      <p><b>입력한 내용은 어디에 저장되나요?</b> 사용 중인 기기의 브라우저에만 저장되고 서버로 전송되지 않습니다. 기기를 바꾸거나 브라우저 데이터를 지우기 전에는 노트 상단의 <b>파일로 내려받기(.json)</b> 버튼으로 파일을 받아 두고, 필요할 때 <b>내려받은 파일 불러오기</b>로 복원하세요.</p>
      <p><b>휴대폰에서도 쓸 수 있나요?</b> 받은 HTML 파일을 휴대폰에서 열면 그대로 쓸 수 있고, 인터넷 연결 없이도 동작합니다. 인쇄 버튼으로 A4 양식도 출력할 수 있습니다.</p>
      <p><b>엑셀과 HTML은 어떻게 같이 쓰나요?</b> 현장 기록은 HTML 노트로 하고, 최종 수치(입찰 예정가, 비용, 목표 매도가, 판단)를 엑셀 한 줄에 옮겨 적으면 물건별 비교와 누적 보관이 됩니다. 엑셀의 초록 칸은 수식이라 잠겨 있고 노란 칸에만 입력합니다.</p>
      <h2>저작권 · 이용 조건</h2>
      <p>© 2026 Land Master Pro. 개인의 학습·기록 목적 사용은 무료입니다. 저작권자의 허락 없이 ① 내용·구조·계산식을 수정해 배포하거나 ② 판매·유료 자료에 포함하거나 ③ 저작권 표시를 지우거나 ④ 다른 사이트·카페·자료에 복제·게시하는 것을 금지합니다. 다른 분께는 파일이 아니라 이 페이지 주소를 알려 주세요. 노트 파일은 원본과 다르게 수정되면 화면에 경고가 표시됩니다.</p>
      <p class="note">이 자료는 학습·기록용 도구이며 법률·세무·투자 자문이 아닙니다. 입찰 판단과 결과는 이용자 본인의 책임입니다.</p>
      <p class="doc-back"><a href="cases.html">← 실전 사례 전체 목록</a></p>
    </div>
    <div class="ad-slot"></div>"""
    write("imjang-note.html", shell(
        "imjang-note.html", "토지 경매 임장 노트 무료 다운로드 | Land Master Pro",
        "토지 경매 임장 체크리스트와 취득세 포함 취득원가·세전 수익 계산을 한 장으로. A4 인쇄·휴대폰·엑셀 누적 보관용 무료 노트.",
        body))



def write(name, content):
    path = os.path.join(OUT, name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print("  ✔", name)


if __name__ == "__main__":
    print("Land Master Pro 빌드 시작…")
    build_facts_data()
    build_index()
    for s in STAGES:
        build_stage(s)
    build_glossary()
    build_guides()
    build_tool_maengji()
    build_tool_sallim()
    build_tool_nongji()
    build_cases()
    build_notices()
    build_guide()
    build_community()
    build_community_archive_placeholder()
    build_about()
    build_privacy()
    if LAND:
        build_land_extras()
    build_misc()
    print("완료! site/ 폴더를 통째로 배포하면 됩니다.")
