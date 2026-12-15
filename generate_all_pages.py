import html
import json
import os
import re
import shutil
import urllib.parse
from bs4 import BeautifulSoup

PROGRAMMES = [
    {
        "slug": "common-courses",
        "name": "Multidisciplinary & Skill Courses",
        "short_name": "Multidisciplinary & Skill Courses",
        "cat": "common",
        "semesters": ["semester-1", "semester-2", "semester-3"]
    },
    {
        "slug": "bca",
        "name": "BCA",
        "short_name": "BCA",
        "cat": "tech",
        "semesters": ["semester-1", "semester-2", "semester-3", "semester-4", "semester-5", "semester-6"]
    },
    {
        "slug": "bsc-it",
        "name": "B.Sc. IT",
        "short_name": "B.Sc. IT",
        "cat": "tech",
        "semesters": ["semester-1", "semester-2", "semester-3", "semester-4", "semester-5", "semester-6"]
    },
    {
        "slug": "bba",
        "name": "BBA",
        "short_name": "BBA",
        "cat": "biz",
        "semesters": ["semester-1", "semester-2", "semester-3", "semester-4", "semester-5", "semester-6"]
    },
    {
        "slug": "bcom",
        "name": "B.Com",
        "short_name": "B.Com",
        "cat": "biz",
        "semesters": ["semester-1", "semester-2", "semester-3", "semester-4", "semester-5", "semester-6"]
    },
    {
        "slug": "bcom-hons",
        "name": "B.Com. (Honours)",
        "short_name": "B.Com. (Honours)",
        "cat": "biz",
        "semesters": ["semester-1", "semester-2", "semester-3", "semester-4", "semester-5", "semester-6"]
    },
    {
        "slug": "ba",
        "name": "B.A. & English Honours",
        "short_name": "B.A. & English Honours",
        "cat": "arts",
        "semesters": ["semester-1", "semester-2", "semester-3", "semester-4", "semester-5", "semester-6"]
    },
    {
        "slug": "bsc-botany",
        "name": "B.Sc. Botany",
        "short_name": "B.Sc. Botany",
        "cat": "botany",
        "semesters": ["semester-1", "semester-2", "semester-3", "semester-4", "semester-5", "semester-6"]
    },
    {
        "slug": "bsc-zoology",
        "name": "B.Sc. Zoology",
        "short_name": "B.Sc. Zoology",
        "cat": "zoology",
        "semesters": ["semester-1", "semester-2", "semester-3", "semester-4", "semester-5", "semester-6"]
    },
    {
        "slug": "bsc-biotechnology",
        "name": "B.Sc. Biotechnology",
        "short_name": "B.Sc. Biotechnology",
        "cat": "biotech",
        "semesters": ["semester-1", "semester-2", "semester-3", "semester-4", "semester-5", "semester-6"]
    },
    {
        "slug": "bsc-biochemistry",
        "name": "B.Sc. Biochemistry",
        "short_name": "B.Sc. Biochemistry",
        "cat": "biotech",
        "semesters": ["semester-1", "semester-2", "semester-3", "semester-4", "semester-5", "semester-6"]
    },
    {
        "slug": "bsc-chemistry",
        "name": "B.Sc. Chemistry",
        "short_name": "B.Sc. Chemistry",
        "cat": "botany",
        "semesters": ["semester-1", "semester-2", "semester-3", "semester-4", "semester-5", "semester-6"]
    },
    {
        "slug": "bsc-mathematics",
        "name": "B.Sc. Mathematics",
        "short_name": "B.Sc. Mathematics",
        "cat": "tech",
        "semesters": ["semester-1", "semester-2", "semester-3", "semester-4", "semester-5", "semester-6"]
    },
    {
        "slug": "bsc-medical",
        "name": "B.Sc. Medical",
        "short_name": "B.Sc. Medical",
        "cat": "zoology",
        "semesters": ["semester-1", "semester-2", "semester-3", "semester-4", "semester-5", "semester-6"]
    },
    {
        "slug": "bsc-non-medical",
        "name": "B.Sc. Non-Medical",
        "short_name": "B.Sc. Non-Medical",
        "cat": "tech",
        "semesters": ["semester-1", "semester-2", "semester-3", "semester-4", "semester-5", "semester-6"]
    },
    {
        "slug": "bsc-physics",
        "name": "B.Sc. Physics",
        "short_name": "B.Sc. Physics",
        "cat": "biotech",
        "semesters": ["semester-1", "semester-2", "semester-3", "semester-4", "semester-5", "semester-6"]
    }
]

CONTRIBUTE_FORM_URL = "https://docs.google.com/forms/d/e/1FAIpQLSdC1dX4d1THZLXO3Szp9-xAwwBAbO_Idczncb11IB54XeaoOA/viewform"

QUICK_ACTIONS = [
    ("biz", "Income Tax Law", "B.Com · Sem 3", "/bcom/semester-3/income-tax-law-and-practice-i-major/"),
    ("biotech", "Molecular Cell Bio", "Biotech · Sem 3", "/bsc-biotechnology/semester-3/molecular-cell-biology-major/"),
    ("zoology", "Anatomy (2024)", "Zoology · Sem 3", "/bsc-zoology/semester-3/comparative-anatomy-of-vertebrates-minor-2024/"),
    ("common", "Physics MDC", "Common · Sem 3", "/common-courses/semester-3/introductory-course-in-physics-mdc/"),
    ("biz", "Corporate Acc.", "B.Com · Sem 5", "/bcom/semester-5/corporate-accounting-major/"),
    ("tech", "C Programming", "BCA · Sem 1", "/bca/semester-1/problem-solving-through-c-major/"),
]

ICONS = {
    "common": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.25" stroke-linecap="round" stroke-linejoin="round"><path d="m12 2 10 5-10 5L2 7z"/><path d="m2 12 10 5 10-5"/><path d="m2 17 10 5 10-5"/></svg>',
    "tech": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.25" stroke-linecap="round" stroke-linejoin="round"><polyline points="4 17 10 11 4 5"/><line x1="12" y1="19" x2="20" y2="19"/></svg>',
    "biz": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.25" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="7" width="20" height="14" rx="2"/><path d="M16 7V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v2"/></svg>',
    "arts": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.25" stroke-linecap="round" stroke-linejoin="round"><path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z"/><path d="M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z"/></svg>',
    "botany": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.25" stroke-linecap="round" stroke-linejoin="round"><path d="M11 20A7 7 0 0 1 9.8 6.1C15.5 5 17 4.48 19 2c1 2 2 4.18 2 8 0 5.5-4.78 10-10 10Z"/><path d="M2 21c0-3 1.85-5.36 5.08-6C9.5 14.52 12 13 13 12"/></svg>',
    "zoology": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.25" stroke-linecap="round" stroke-linejoin="round"><path d="M10 2v7.31"/><path d="M14 9.3V1.99"/><path d="M8.5 2h7"/><path d="M14 9.3a6.5 6.5 0 1 1-4 0"/></svg>',
    "biotech": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.25" stroke-linecap="round" stroke-linejoin="round"><path d="M9 3h6"/><path d="M10 3v6l-5.5 9.5A2 2 0 0 0 6.2 21h11.6a2 2 0 0 0 1.7-2.5L14 9V3"/></svg>',
}

LOGO_SVG = '<svg width="26" height="26" viewBox="0 0 26 26" aria-hidden="true"><rect width="26" height="26" rx="7" fill="#efe8db" stroke="rgba(66,48,20,0.16)" stroke-width="1"/><path d="M8 6.5h6.5L18.5 10.5v9a1 1 0 0 1-1 1h-9.5a1 1 0 0 1-1-1v-12a1 1 0 0 1 1-1z" fill="#fcfaf6" stroke="#8a531d" stroke-width="1.4"/><path d="M14.5 6.5v4h4" fill="none" stroke="#8a531d" stroke-width="1.3"/><line x1="10" y1="13.5" x2="16" y2="13.5" stroke="#a9692e" stroke-width="1.5" stroke-linecap="round"/><line x1="10" y1="16.5" x2="14" y2="16.5" stroke="#221f1b" stroke-width="1.5" stroke-linecap="round"/></svg>'
ACTIVE_ICON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/></svg>'
UPLOAD_ICON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="17 8 12 3 7 8"/><line x1="12" y1="3" x2="12" y2="15"/></svg>'
SHARE_ICON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 11.5a8.38 8.38 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.38 8.38 0 0 1-3.8-.9L3 21l1.9-5.7a8.38 8.38 0 0 1-.9-3.8 8.5 8.5 0 0 1 4.7-7.6 8.38 8.38 0 0 1 3.8-.9h.5a8.48 8.48 0 0 1 8 8v.5z"/></svg>'

SEARCH_ICON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/></svg>'
MENU_ICON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><line x1="4" y1="7" x2="20" y2="7"/><line x1="4" y1="12" x2="20" y2="12"/><line x1="4" y1="17" x2="20" y2="17"/></svg>'
INFO_ICON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><line x1="12" y1="16" x2="12" y2="12"/><line x1="12" y1="8" x2="12.01" y2="8"/></svg>'
USERS_ICON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>'
GRAD_ICON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 10v6M2 10l10-5 10 5-10 5z"/><path d="M6 12v5c3 3 9 3 12 0v-5"/></svg>'
CHEVRON_ICON = '<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><polyline points="6 9 12 15 18 9"/></svg>'
CHEVRON_RIGHT = '<svg class="b-chev" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="9 18 15 12 9 6"/></svg>'

FOLDER_SVG = '<svg viewBox="0 0 32 26" fill="currentColor"><path d="M2 5a3 3 0 0 1 3-3h6.2a2.5 2.5 0 0 1 1.9.9l1.4 1.6a1 1 0 0 0 .8.4H27a3 3 0 0 1 3 3v14a3 3 0 0 1-3 3H5a3 3 0 0 1-3-3V5z"/></svg>'

SOCIAL_LINKS_HTML = """  <a href="https://t.me/sahilsleem" aria-label="Telegram" title="Telegram"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21.5 3 2.5 10.4l6 2.3 2.3 6.2 3.2-4 4.8 3.6z"/><path d="m8.5 12.7 13-9.7"/></svg></a>
  <a href="https://www.instagram.com/sahilsleem/" aria-label="Instagram" title="Instagram"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><line x1="17.5" y1="6.5" x2="17.51" y2="6.5"/></svg></a>
  <a href="mailto:examstash1@gmail.com" aria-label="Email" title="Email"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z"/><polyline points="22,6 12,13 2,6"/></svg></a>"""

HEADER_HTML = f"""<div class="hdr-wrap">
<div class="hdr-shell">
<header class="hdr">
<a class="brand" href="/"><span class="es-mark" aria-hidden="true">ES</span><span class="brand-txt">ExamStash</span></a>
<div class="hdr-acts">
  <button class="ico-btn hdr-search-btn" type="button" data-open-search aria-label="Search papers" title="Search papers">{SEARCH_ICON}</button>
  <button id="menu-toggle" class="ico-btn menu-btn" type="button" aria-label="Menu" aria-expanded="false" aria-controls="glass-menu">{MENU_ICON}</button>
</div>
</header>
<nav id="glass-menu" class="glass-menu" aria-label="Site menu" hidden>
  <a class="gm-item" href="/contribute/">{UPLOAD_ICON}Upload paper</a>
  <a class="gm-item" href="/support/">{ACTIVE_ICON}Keep site active</a>
  <a class="gm-item" href="/contributors/">{USERS_ICON}Contributors</a>
  <a class="gm-item" href="/about/">{INFO_ICON}About</a>
  <div class="gm-div"></div>
  <div class="soc gm-soc" aria-label="Social media accounts">
{SOCIAL_LINKS_HTML}
  </div>
</nav>
</div>
</div>"""

HOME_HEADER_HTML = HEADER_HTML

def build_bnav(active="home"):
    return ""

def build_footer(share_msg=None, share_url=None, is_home=False):
    if not is_home:
        return ""
    return f"""<footer class="foot-home">
<nav class="soc" aria-label="Social links">
{SOCIAL_LINKS_HTML}
</nav>
<div class="info-links">
  <a href="/about/">About</a><span class="foot-dot" aria-hidden="true">·</span>
  <a href="/contact/">Contact</a><span class="foot-dot" aria-hidden="true">·</span>
  <a href="/contributors/">Contributors</a><span class="foot-dot" aria-hidden="true">·</span>
  <a href="/privacy/">Privacy</a><span class="foot-dot" aria-hidden="true">·</span>
  <a href="/terms/">Terms</a><span class="foot-dot" aria-hidden="true">·</span>
  <a href="/dmca/">DMCA</a>
</div>
<div class="foot-sig">ExamStash · Islamia College, Srinagar</div>
</footer>"""

HOME_FOOTER_HTML = build_footer(is_home=True)
FOOTER_HTML = ""

def format_count(papers, syllabi):
    parts = []
    if papers > 0:
        parts.append(f"{papers} paper" if papers == 1 else f"{papers} papers")
    if syllabi > 0:
        parts.append(f"{syllabi} syllabus" if syllabi == 1 else f"{syllabi} syllabi")
    return " · ".join(parts)

FONT_LINKS = """<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@600;700&family=Fraunces:opsz,wght@9..144,500;9..144,600&family=Inter:wght@400;500;600&display=swap">"""

def build_head(title, description, canonical_url, og_title=None, og_desc=None, extra_meta=""):
    og_title = og_title or title
    og_desc = og_desc or description
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
<title>{title}</title>
<meta name="description" content="{description}">
<link rel="canonical" href="{canonical_url}">
{extra_meta}<!-- Open Graph / Facebook -->
<meta property="og:type" content="website">
<meta property="og:site_name" content="ExamStash">
<meta property="og:title" content="{og_title}">
<meta property="og:description" content="{og_desc}">
<meta property="og:url" content="{canonical_url}">
<meta property="og:image" content="https://examstash.online/assets/images/og-preview.svg">
<!-- Twitter -->
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{og_title}">
<meta name="twitter:description" content="{og_desc}">
<meta name="twitter:image" content="https://examstash.online/assets/images/og-preview.svg">
<link rel="manifest" href="/manifest.json">
<meta name="theme-color" content="#f3ede2">
<link rel="icon" type="image/svg+xml" href="/assets/icons/icon.svg">
<link rel="apple-touch-icon" href="/assets/icons/icon.svg">
{FONT_LINKS}
<link rel="stylesheet" href="/style.css?v=42">
<script defer src="/assets/js/analytics.js?v=42"></script>
</head>"""

def build_transcript_html(tr_data):
    if not tr_data:
        return ""
    meta = html.escape(tr_data.get("meta", ""))
    sec_html = []
    for sec in tr_data.get("sections", []):
        name = html.escape(sec["name"])
        qs = "\n".join(f"<li>{html.escape(q)}</li>" for q in sec["questions"])
        sec_html.append(f'<p class="tr-sec">{name}</p><ul>{qs}</ul>')
    return f"""<details class="transcript">
  <summary><span>Read Questions as Text</span><span class="tr-tog" aria-hidden="true">{CHEVRON_ICON}</span></summary>
  <div class="tr-body">
    <div class="tr-meta"><span>{meta}</span><button id="copy-tr-btn" class="spot-close" type="button">Copy All</button></div>
    <div id="tr-content">
      {chr(10).join(sec_html)}
    </div>
  </div>
</details>"""

def main():
    print("Collecting resource data across all programmes...")
    data = {}
    search_index = []
    transcripts = {}
    if os.path.exists("paper_transcripts.json"):
        with open("paper_transcripts.json", "r", encoding="utf-8") as tf:
            transcripts = json.load(tf)

    grand_papers = 0
    grand_syllabi = 0

    for prog in PROGRAMMES:
        slug = prog["slug"]
        prog_data = {"semesters": {}, "total_papers": 0, "total_syllabi": 0}
        search_index.append({"n": prog["short_name"], "u": f"/{slug}/", "t": "course"})

        for sem in prog["semesters"]:
            sem_path = os.path.join(slug, sem)
            sem_data = {"papers": [], "syllabi": []}
            sem_num = sem.replace("semester-", "")

            if os.path.exists(sem_path):
                subdirs = sorted([d for d in os.listdir(sem_path) if os.path.isdir(os.path.join(sem_path, d))])
                for d in subdirs:
                    sub_index = os.path.join(sem_path, d, "index.html")
                    if os.path.exists(sub_index):
                        with open(sub_index, "r", encoding="utf-8") as f:
                            c = f.read()

                        soup = BeautifulSoup(c, "html.parser")
                        h1_tag = soup.find("h1")
                        title = h1_tag.get_text().strip() if h1_tag else d.replace("-", " ").title()

                        page_title = soup.title.string.strip() if soup.title else f"{title} | ExamStash"
                        meta_desc = soup.find("meta", attrs={"name": "description"})
                        page_desc = meta_desc["content"].strip() if meta_desc and "content" in meta_desc.attrs else f"View or download {title} for {prog['short_name']} at Islamia College."

                        m_local_pdf = re.search(r'href=[\x22\x27](/assets/papers/[^\x22\x27\s>]+\.pdf)[\x22\x27]', c)
                        m_local_img = re.search(r'src=[\x22\x27](/assets/papers/[^\x22\x27\s>]+\.(?:jpg|jpeg|png|webp))[\x22\x27]', c)
                        m_drive = re.search(r'href=[\x22\x27](https://drive\.google\.com/[^\x22\x27\s>]+)[\x22\x27]', c)
                        drive_link = m_drive.group(1) if m_drive else "#"
                        local_pdf = m_local_pdf.group(1) if m_local_pdf else None
                        local_img = m_local_img.group(1) if m_local_img else None

                        is_syllabus = "syllabus" in d.lower()
                        url = f"/{slug}/{sem}/{d}/"

                        item = {
                            "slug": d,
                            "title": title,
                            "page_title": page_title,
                            "page_desc": page_desc,
                            "drive_link": drive_link,
                            "local_pdf": local_pdf,
                            "local_img": local_img,
                            "url": url
                        }

                        if is_syllabus:
                            sem_data["syllabi"].append(item)
                        else:
                            sem_data["papers"].append(item)

                        search_index.append({
                            "n": title,
                            "c": prog["short_name"],
                            "s": f"Sem {sem_num}",
                            "u": url,
                            "t": "syllabus" if is_syllabus else "paper"
                        })

            p_cnt = len(sem_data["papers"])
            s_cnt = len(sem_data["syllabi"])
            sem_data["count_str"] = format_count(p_cnt, s_cnt)
            prog_data["semesters"][sem] = sem_data
            prog_data["total_papers"] += p_cnt
            prog_data["total_syllabi"] += s_cnt

        prog_data["count_str"] = format_count(prog_data["total_papers"], prog_data["total_syllabi"])
        data[slug] = prog_data
        grand_papers += prog_data["total_papers"]
        grand_syllabi += prog_data["total_syllabi"]
        print(f"  {slug}: {prog_data['total_papers']} papers, {prog_data['total_syllabi']} syllabi -> '{prog_data['count_str']}'")

    os.makedirs(os.path.join("assets", "js"), exist_ok=True)
    with open(os.path.join("assets", "js", "search-index.json"), "w", encoding="utf-8") as sf:
        json.dump(search_index, sf, separators=(",", ":"), ensure_ascii=False)
    print(f"Generated search-index.json ({len(search_index)} entries)")

    print("\n1. Generating Home Page (index.html)...")
    home_extra = """<meta name="google-site-verification" content="-XvMSdU_BJpLdQ2gJreW-AkOWLhSFMGMdVF2F_nroP4">
<script async crossorigin="anonymous" src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-1741354477413638"></script>
<!-- Schema.org JSON-LD -->
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "WebSite",
  "name": "ExamStash · Islamia College Past Papers & Syllabus",
  "url": "https://examstash.online/"
}
</script>
"""
    home_head = build_head(
        title="Islamia College of Science and Commerce · Past Papers & Syllabus",
        description="Download free previous year question papers and syllabus for Islamia College of Science and Commerce (ICSC) Srinagar. BCA, B.Sc. IT, BBA, B.Com, B.A. and B.Sc. streams.",
        canonical_url="https://examstash.online/",
        extra_meta=home_extra
    )

    total_docs = grand_papers + grand_syllabi
    home_wa = urllib.parse.quote("📚 ExamStash · Free past papers & syllabus archive for Islamia College, Srinagar:\nhttps://examstash.online/")

    hero_sec = f"""<section class="hero" aria-label="ExamStash">
<div class="fl-eyebrow">ISLAMIA COLLEGE, SRINAGAR</div>
<h1 class="hero-h"><span>Past question papers</span><br><span class="h-line2">and <em id="hero-word" class="tilt-word">syllabus.</em></span></h1>
<button class="hero-search" type="button" data-open-search>{SEARCH_ICON}<span>Search subject, batch, or semester</span></button>
</section>"""

    common_sec = ""
    browse_cards = []
    empty_chips = []
    for prog in PROGRAMMES:
        s_slug = prog["slug"]
        cat = prog["cat"]
        c_str = data[s_slug]["count_str"]
        total_p = data[s_slug]["total_papers"] + data[s_slug]["total_syllabi"]
        p_name = prog["short_name"].replace("&", "&amp;")
        if s_slug == "common-courses":
            common_sec = f"""<section id="common" class="reveal">
<div class="sec-head"><h2>Common <em>courses</em></h2></div>
<div class="common-box">
<a class="r b-card b-common" href="/{s_slug}/">
  <span class="b-l"><span class="st-ic" aria-hidden="true">{ICONS[cat]}</span><span class="b-meta"><span class="b-name">{p_name}</span><i class="b-sub">{c_str}</i></span></span>
  {CHEVRON_RIGHT}
</a>
</div>
</section>"""
        elif total_p > 0:
            browse_cards.append(f"""<a class="r b-card" href="/{s_slug}/">
  <span class="b-l"><span class="st-ic" aria-hidden="true">{ICONS[cat]}</span><span class="b-meta"><span class="b-name">{p_name}</span><i class="b-sub">{c_str}</i></span></span>
  {CHEVRON_RIGHT}
</a>""")
        else:
            empty_chips.append(f"""<a class="r chip-r" href="/{s_slug}/">
  <span class="chip-name"><b>{p_name}</b><i></i></span>
  <span class="chip-act">Add paper</span>
</a>""")

    browse_sec = f"""<section id="browse" class="reveal">
<div class="sec-head"><h2>All <em>courses</em></h2></div>
<div class="browse-grid">
{chr(10).join(browse_cards)}
</div>
</section>"""

    empty_sec = f"""<section class="reveal" aria-label="Needs papers">
<div class="sec-head"><h2>Needs <em>papers</em></h2></div>
<p class="needs-note">These streams have no papers yet. Share a scan to open the archive for your batch.</p>
<div class="needs-list">
{chr(10).join(empty_chips)}
</div>
</section>"""

    hub_sec = f"""<section id="support" class="reveal" aria-label="Contribute and explore">
<div class="sec-head"><h2>Contribute &amp; <em>explore</em></h2></div>
<div class="hub-group">
  <a class="hub-row" href="/contribute/">
    <span class="b-l"><span class="st-ic" aria-hidden="true">{UPLOAD_ICON}</span><span class="b-meta"><span class="b-name">Upload past papers</span><i class="b-sub">Share a quick scan or PDF</i></span></span>
    {CHEVRON_RIGHT}
  </a>
  <a class="hub-row" href="/support/">
    <span class="b-l"><span class="st-ic" aria-hidden="true">{ACTIVE_ICON}</span><span class="b-meta"><span class="b-name">Keep the site active</span><i class="b-sub">Paid through Sep 2027 · Support via UPI</i></span></span>
    {CHEVRON_RIGHT}
  </a>
  <a class="hub-row" href="https://studentkit.in" target="_blank" rel="noopener">
    <span class="b-l"><span class="st-ic" aria-hidden="true">{GRAD_ICON}</span><span class="b-meta"><span class="b-name">Student Kit</span><i class="b-sub">Study tools built for college students</i></span></span>
    {CHEVRON_RIGHT}
  </a>
</div>
</section>"""

    home_body = f"""<body class="is-home">
{HOME_HEADER_HTML}
<main>
{hero_sec}
{common_sec}
{browse_sec}
{empty_sec}
{hub_sec}
{HOME_FOOTER_HTML}
</main>
</body>
</html>"""

    with open("index.html", "w", encoding="utf-8") as f:
        f.write(home_head + "\n" + home_body)

    print("2. Generating Programme Pages...")
    for prog in PROGRAMMES:
        slug = prog["slug"]
        short_name = prog["short_name"]
        cat = prog["cat"]
        prog_path = os.path.join(slug, "index.html")

        prog_title = f"{short_name} Past Papers & Syllabus · Islamia College"
        prog_desc = f"Download free previous year question papers and syllabi for {short_name} at Islamia College of Science & Commerce, Srinagar."
        canonical_url = f"https://examstash.online/{slug}/"

        if os.path.exists(prog_path):
            with open(prog_path, "r", encoding="utf-8") as f:
                soup = BeautifulSoup(f.read(), "html.parser")
            if soup.title:
                prog_title = soup.title.string.strip().replace("—", "·")
            md = soup.find("meta", attrs={"name": "description"})
            if md and "content" in md.attrs:
                prog_desc = md["content"].strip()

        prog_head = build_head(
            title=prog_title,
            description=prog_desc,
            canonical_url=canonical_url,
            extra_meta='<script async crossorigin="anonymous" src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-1741354477413638"></script>\n'
        )

        sem_cards = []
        for sem in prog["semesters"]:
            sem_data = data[slug]["semesters"].get(sem, {"count_str": ""})
            c_str = sem_data["count_str"]
            sem_num = sem.replace("semester-", "")
            num_badge = f"0{sem_num}" if len(sem_num) == 1 else sem_num
            sem_cards.append(f"""<a class="r b-card" href="/{slug}/{sem}/">
  <span class="b-l"><span class="st-ic" aria-hidden="true" style="font:600 13px/1 var(--dp)">{num_badge}</span><span class="b-meta"><span class="b-name">Semester {sem_num}</span><i class="b-sub">{c_str or "No papers yet"}</i></span></span>
  {CHEVRON_RIGHT}
</a>""")

        prog_canonical = f"https://examstash.online/{slug}/"
        prog_share_msg = f"{short_name} past papers and syllabus on ExamStash:\n{prog_canonical}"
        prog_footer = build_footer(prog_share_msg, prog_canonical)

        prog_body = f"""<body>
{HEADER_HTML}
<main>
<div class="sub-head">
  <p class="bc"><a href="/">Home</a> / {short_name}</p>
  <h1 class="page-h">{short_name}</h1>
  <p class="sub-meta">{data[slug]["count_str"] or "No papers yet"}</p>
</div>
<section>
  <div class="browse-grid">
  {chr(10).join(sem_cards)}
  </div>
</section>
{prog_footer}
</main>
{build_bnav("browse")}
</body>
</html>"""

        with open(prog_path, "w", encoding="utf-8") as f:
            f.write(prog_head + "\n" + prog_body)

    print("3. Generating Semester Pages and Subject Pages...")
    for prog in PROGRAMMES:
        slug = prog["slug"]
        short_name = prog["short_name"]

        for sem in prog["semesters"]:
            sem_dir = os.path.join(slug, sem)
            if not os.path.exists(sem_dir):
                continue

            sem_num = sem.replace("semester-", "")
            sem_display = f"Semester {sem_num}"
            sem_index_path = os.path.join(sem_dir, "index.html")

            sem_title = f"{short_name} {sem_display} Past Papers & Syllabus · Islamia College"
            sem_desc = f"Download previous year question papers and syllabi for {short_name} {sem_display} at Islamia College of Science & Commerce, Srinagar."
            canonical_url = f"https://examstash.online/{slug}/{sem}/"

            if os.path.exists(sem_index_path):
                with open(sem_index_path, "r", encoding="utf-8") as f:
                    soup = BeautifulSoup(f.read(), "html.parser")
                if soup.title:
                    sem_title = soup.title.string.strip()
                md = soup.find("meta", attrs={"name": "description"})
                if md and "content" in md.attrs:
                    sem_desc = md["content"].strip()

            sem_head = build_head(
                title=sem_title,
                description=sem_desc,
                canonical_url=canonical_url,
                extra_meta='<script async crossorigin="anonymous" src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-1741354477413638"></script>\n'
            )

            sem_data = data[slug]["semesters"].get(sem, {"papers": [], "syllabi": []})
            has_both = bool(sem_data["papers"] and sem_data["syllabi"])
            sem_count_lbl = format_count(len(sem_data["papers"]), len(sem_data["syllabi"]))

            content_blocks = []
            if sem_data["papers"]:
                p_rows = []
                for idx, p in enumerate(sem_data["papers"], 1):
                    p_rows.append(f'<a class="num-row" href="{p["url"]}"><span class="num-idx">{idx:02d}</span><span class="q-txt" style="flex:1"><b>{p["title"]}</b></span><span class="r-tag">Paper</span></a>')
                hdr_p = f'<p class="sec-kicker">Question papers</p>\n' if has_both else ''
                content_blocks.append(f"""<section>{hdr_p}<div class="card">\n{chr(10).join(p_rows)}\n</div></section>""")

            if sem_data["syllabi"]:
                s_rows = []
                for idx, s in enumerate(sem_data["syllabi"], 1):
                    s_rows.append(f'<a class="num-row" href="{s["url"]}"><span class="num-idx">{idx:02d}</span><span class="q-txt" style="flex:1"><b>{s["title"]}</b></span><span class="r-tag">Syllabus</span></a>')
                hdr_s = f'<p class="sec-kicker">Syllabus</p>\n' if has_both else ''
                content_blocks.append(f"""<section>{hdr_s}<div class="card">\n{chr(10).join(s_rows)}\n</div></section>""")

            if content_blocks:
                common_jump = f'<a class="contrib-lnk" href="/common-courses/{sem}/">Common Courses (Sem {sem_num})</a>' if (slug != "common-courses" and sem_num in ("1", "2", "3")) else ""
                content_blocks.append(f"""<section class="sem-contrib" aria-label="Upload a paper">
  <h2 class="contrib-h">Missing a paper from {sem_display}?</h2>
  <p class="contrib-p">Share a scan or PDF for {short_name} to help the next batch.</p>
  <div class="contrib-acts">
    <a class="pill-cta contrib-btn" href="/contribute/">Upload a paper</a>
    {common_jump}
  </div>
</section>""")
            else:
                content_blocks.append(f"""<section class="ff-card" style="text-align:center;align-items:center">
<div>
  <h2 class="pb-title">Nothing here yet</h2>
  <p class="pb-p" style="margin-top:8px">No question papers or syllabus uploaded yet for {short_name} {sem_display}.</p>
</div>
<div class="acts" style="justify-content:center">
  <a class="pill-cta contrib-btn" href="/contribute/">Be the first to upload</a>
</div>
</section>""")

            sem_share_msg = f"{short_name} {sem_display} past papers and syllabus on ExamStash:\n{canonical_url}"
            sem_footer = build_footer(sem_share_msg, canonical_url)

            sem_body = f"""<body>
{HEADER_HTML}
<main class="sem-main">
<div class="sub-head">
  <p class="bc"><a href="/">Home</a> / <a href="/{slug}/">{short_name}</a> / {sem_display}</p>
  <h1 class="page-h">{sem_display}</h1>
  {f'<p class="sub-meta">{sem_count_lbl}</p>' if sem_count_lbl else ''}
</div>
{chr(10).join(content_blocks)}
{sem_footer}
</main>
{build_bnav("browse")}
</body>
</html>"""

            with open(sem_index_path, "w", encoding="utf-8") as f:
                f.write(sem_head + "\n" + sem_body)

            all_subjects = sem_data["papers"] + sem_data["syllabi"]
            for sub in all_subjects:
                sub_path = os.path.join(sem_dir, sub["slug"], "index.html")
                sub_title = sub["page_title"]
                sub_desc = sub["page_desc"]
                sub_canonical = f"https://examstash.online/{slug}/{sem}/{sub['slug']}/"
                tr_key = f"{slug}/{sem}/{sub['slug']}"
                transcript_html = build_transcript_html(transcripts.get(tr_key))

                if sub.get("local_img"):
                    img_url = sub["local_img"]
                    pdf_url = sub.get("local_pdf") or img_url
                    viewer_html = f"""<div class="reader-bar">
  <div class="acts">
    <button id="clean-scan-btn" class="tactile" type="button">Clean Scan</button>
    <button id="fs-btn" class="tactile" type="button">Fullscreen</button>
  </div>
  <div class="acts">
    <a class="tactile-pri" href="{pdf_url}" download>Download PDF</a>
    <a class="tactile" href="{img_url}" target="_blank" rel="noopener">Full Image</a>
  </div>
</div>
<button id="fs-close" class="tactile-pri fs-close" type="button">Close</button>
<div id="viewer-box" class="paper-view">
  <a href="{img_url}" target="_blank" rel="noopener"><img src="{img_url}" alt="{sub['title']}" loading="lazy"></a>
</div>
{transcript_html}"""
                else:
                    m_id = re.search(r'(?:/file/d/|id=)([a-zA-Z0-9_-]{20,})', sub['drive_link'])
                    if m_id:
                        file_id = m_id.group(1)
                        preview_url = f"https://drive.google.com/file/d/{file_id}/preview"
                        download_url = f"https://drive.google.com/uc?export=download&id={file_id}"
                        open_drive_url = f"https://drive.google.com/file/d/{file_id}/view?usp=sharing"
                    else:
                        preview_url = sub['drive_link']
                        download_url = sub['drive_link']
                        open_drive_url = sub['drive_link']
                    viewer_html = f"""<div class="reader-bar">
  <div class="acts">
    <button id="fs-btn" class="tactile" type="button">Fullscreen</button>
  </div>
  <div class="acts">
    <a class="tactile-pri" href="{download_url}">Download PDF</a>
    <a class="tactile" href="{open_drive_url}" target="_blank" rel="noopener">Open in Drive</a>
  </div>
</div>
<button id="fs-close" class="tactile-pri fs-close" type="button">Close</button>
<div id="viewer-box" class="pdf-frame">
  <iframe src="{preview_url}" loading="lazy" allow="autoplay; fullscreen" title="{sub['title']} PDF Reader"></iframe>
</div>
{transcript_html}"""

                wa_msg = f"{sub['title']} ({short_name} {sem_display}) · ExamStash:\n{sub_canonical}"
                sub_footer = build_footer(wa_msg, sub_canonical)

                sub_head = build_head(
                    title=sub_title,
                    description=sub_desc,
                    canonical_url=sub_canonical,
                    extra_meta='<script async crossorigin="anonymous" src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-1741354477413638"></script>\n'
                )

                sub_body = f"""<body>
{HEADER_HTML}
<main style="gap:18px">
<div>
  <p class="bc"><a href="/">Home</a> / <a href="/{slug}/">{short_name}</a> / <a href="/{slug}/{sem}/">{sem_display}</a> / {sub['title']}</p>
  <h1 class="page-h">{sub['title']}</h1>
</div>
{viewer_html}
{sub_footer}
</main>
{build_bnav("browse")}
</body>
</html>"""

                with open(sub_path, "w", encoding="utf-8") as f:
                    f.write(sub_head + "\n" + sub_body)

    print("4. Generating Other Pages (about, contact, contribute, privacy, terms, dmca, 404)...")

    def write_info_page(path, title, desc, canon, bc_label, h1_txt, body_html, bnav="home"):
        head = build_head(
            title=title, description=desc, canonical_url=canon,
            extra_meta='<script async crossorigin="anonymous" src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-1741354477413638"></script>\n'
        )
        body = f"""<body>
{HEADER_HTML}
<main style="gap:20px">
<div>
  <p class="bc"><a href="/">Home</a> / {bc_label}</p>
  <h1 class="page-h">{h1_txt}</h1>
</div>
<div class="card" style="padding:18px">
{body_html}
</div>
{FOOTER_HTML}
</main>
{build_bnav(bnav)}
</body>
</html>"""
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(head + "\n" + body)

    write_info_page(
        "about/index.html",
        "About ExamStash · Independent Academic Resource",
        "ExamStash has free past papers and syllabus for students of Islamia College of Science & Commerce, Srinagar.",
        "https://examstash.online/about/",
        "About", "About",
        '<p class="hero-lead" style="margin-top:0;max-width:none">ExamStash is a free student archive for Islamia College of Science &amp; Commerce, Srinagar.</p>'
        '<p class="pb-p" style="margin-top:10px;max-width:none"><b>Note:</b> Everything available is already listed on the site, so please don\'t message personally for papers. Missing one? <a href="/contribute/" style="text-decoration:underline;color:var(--at)">Upload it here</a>.</p>'
    )
    write_info_page(
        "contact/index.html",
        "Contact · ExamStash",
        "Contact ExamStash for inquiries, paper submissions, or feedback.",
        "https://examstash.online/contact/",
        "Contact", "Contact",
        '<p class="hero-lead" style="margin-top:0;max-width:none">Email <a href="mailto:examstash1@gmail.com" style="text-decoration:underline;color:var(--at)">examstash1@gmail.com</a> for feedback or corrections.</p>'
        '<p class="pb-p" style="margin-top:10px;max-width:none">Please don\'t message requesting papers, as all available materials are already listed on the site. To submit a missing paper, visit <a href="/contribute/" style="text-decoration:underline;color:var(--at)">Upload Paper</a>.</p>'
    )
    write_info_page(
        "privacy/index.html",
        "Privacy Policy · ExamStash",
        "Privacy policy and data disclosures for ExamStash.",
        "https://examstash.online/privacy/",
        "Privacy", "Privacy Policy",
        '<p class="pb-p" style="max-width:none">ExamStash does not collect personal data or require accounts. Google AdSense and Google Analytics may use cookies to serve ads and analyze anonymous traffic.</p>'
    )
    terms_head = build_head(
        title="Terms &amp; Disclaimer · ExamStash",
        description="Terms of service and non-affiliation disclaimer for ExamStash.",
        canonical_url="https://examstash.online/terms/",
        extra_meta='<script async crossorigin="anonymous" src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-1741354477413638"></script>\n'
    )
    terms_body = f"""<body>
{HEADER_HTML}
<main style="gap:20px">
<div><p class="bc"><a href="/">Home</a> / Terms</p><h1 class="page-h">Terms</h1></div>
<div class="card" style="padding:18px"><p class="pb-p" style="max-width:none">ExamStash is an independent student resource and is not affiliated with Islamia College of Science &amp; Commerce. All study materials are for educational reference.</p></div>
{FOOTER_HTML}
</main>
{build_bnav("home")}
</body>
</html>"""
    with open("terms/index.html", "w", encoding="utf-8") as f:
        f.write(terms_head + "\n" + terms_body)

    write_info_page(
        "dmca/index.html",
        "DMCA · ExamStash",
        "DMCA and copyright policy for ExamStash.",
        "https://examstash.online/dmca/",
        "DMCA", "DMCA",
        '<p class="pb-p" style="max-width:none">If you believe content infringes your copyright, email <a href="mailto:examstash1@gmail.com" style="text-decoration:underline;color:var(--at)">examstash1@gmail.com</a> or message on <a href="https://t.me/sahilsleem" style="text-decoration:underline;color:var(--at)">Telegram</a> for prompt removal.</p>'
    )

    site_data = {"contributors": []}
    if os.path.exists("site_data.json"):
        with open("site_data.json", "r", encoding="utf-8") as sdf:
            site_data.update(json.load(sdf))
    contrib_names = list(site_data.get("contributors", []))
    if contrib_names:
        c_list_html = '<div class="contrib-tags">' + "".join(f'<span class="cname">{html.escape(str(n))}</span>' for n in contrib_names) + '</div>'
    else:
        c_list_html = '<p class="pb-p" style="margin-top:12px;color:var(--mu)">No names added yet. Include your name in the form when uploading a paper.</p>'

    write_info_page(
        "contributors/index.html",
        "Contributors · ExamStash",
        "Students who contribute past question papers and syllabi to ExamStash for Islamia College, Srinagar.",
        "https://examstash.online/contributors/",
        "Contributors", "Contributors",
        '<p class="pb-p" style="margin-top:0">Thank you to the students who keep this archive growing by sharing question papers and syllabi for upcoming batches.</p>'
        + c_list_html
        + '<div style="margin-top:18px"><a class="btn-pill" href="/contribute/">' + UPLOAD_ICON + 'Upload &amp; add your name</a></div>'
    )

    support_html = """<div id="upi-page" class="upi-body">
  <p class="upi-lead">ExamStash stays open with no logins or paywalls. Domain and hosting are paid through September 2027. If the site helped you prepare, any contribution goes directly toward keeping the archive active for upcoming batches.</p>
  <div class="upi-amts">
    <button type="button" class="upi-chip" data-amt="10">₹10</button>
    <button type="button" class="upi-chip active" data-amt="50">₹50</button>
    <button type="button" class="upi-chip" data-amt="100">₹100</button>
    <button type="button" class="upi-chip" data-amt="">Custom</button>
  </div>
  <input id="upi-custom-in" class="upi-custom" type="number" inputmode="numeric" min="1" max="100000" placeholder="Enter any ₹ amount (optional)" hidden>
  <div class="upi-qr" id="upi-qr-box"></div>
  <p class="upi-cap" id="upi-cap-txt">₹50 toward domain &amp; hosting</p>
  <div class="upi-id-row">
    <span class="upi-id">sahilsleem@ybl</span>
    <button type="button" class="spot-close" id="upi-copy-btn">Copy ID</button>
  </div>
  <a class="btn-pill upi-open-btn" id="upi-app-lnk" href="upi://pay?pa=sahilsleem@ybl&amp;pn=ExamStash&amp;am=50&amp;cu=INR">Open UPI App</a>
  <p class="upi-note">Scan the QR code or copy the UPI ID into GPay, PhonePe, Paytm, or BHIM.</p>
</div>"""

    write_info_page(
        "support/index.html",
        "Keep the Site Active · ExamStash",
        "Support domain and hosting for ExamStash via UPI to keep free past papers and syllabus online.",
        "https://examstash.online/support/",
        "Keep site active", "Keep the site active",
        support_html
    )

    os.makedirs("contribute", exist_ok=True)
    contribute_head = build_head(
        title="Contribute Past Papers & Syllabi · ExamStash",
        description="Contribute previous year question papers and syllabi to ExamStash for Islamia College of Science and Commerce.",
        canonical_url="https://examstash.online/contribute/",
        extra_meta='<script async crossorigin="anonymous" src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-1741354477413638"></script>\n'
    )
    contribute_body = f"""<body>
{HEADER_HTML}
<main style="gap:20px">
<div>
  <p class="bc"><a href="/">Home</a> / Upload</p>
  <h1 class="page-h">Share a Paper</h1>
</div>
<section class="ff-card">
  <div>
    <h2 class="pb-title">Upload a <em>question paper</em></h2>
    <p class="pb-p" style="margin-top:8px">Submitted PDFs or photos are reviewed and added directly to ExamStash for students at ICSC. Add your name in the form if you'd like to be listed in Contributors.</p>
  </div>
  <div class="acts">
    <a class="btn-pill" href="{CONTRIBUTE_FORM_URL}" target="_blank" rel="noopener">{UPLOAD_ICON}Upload via Google Form</a>
  </div>
</section>
{FOOTER_HTML}
</main>
{build_bnav("upload")}
</body>
</html>"""
    with open("contribute/index.html", "w", encoding="utf-8") as f:
        f.write(contribute_head + "\n" + contribute_body)

    notfound_head = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
<title>Page Not Found · ExamStash</title>
<meta name="description" content="Page not found on ExamStash.">
<link rel="manifest" href="/manifest.json">
<meta name="theme-color" content="#f3ede2">
<link rel="icon" type="image/svg+xml" href="/assets/icons/icon.svg">
<link rel="apple-touch-icon" href="/assets/icons/icon.svg">
{FONT_LINKS}
<link rel="stylesheet" href="/style.css?v=42">
<script defer src="/assets/js/analytics.js?v=42"></script>
</head>"""
    notfound_body = f"""<body>
{HEADER_HTML}
<main style="gap:18px">
<h1 class="page-h">404</h1>
<p class="pb-p">Page not found. <a href="/" style="text-decoration:underline;color:var(--at)">Return home</a></p>
{FOOTER_HTML}
</main>
{build_bnav("home")}
</body>
</html>"""
    with open("404.html", "w", encoding="utf-8") as f:
        f.write(notfound_head + "\n" + notfound_body)

    print("5. Syncing to islamia-college mirror...")
    for prog in PROGRAMMES:
        slug = prog["slug"]
        src = slug
        dst = os.path.join("islamia-college", slug)
        if os.path.exists(dst):
            shutil.rmtree(dst)
        shutil.copytree(src, dst)

    ic_terms_dir = os.path.join("islamia-college", "terms")
    os.makedirs(ic_terms_dir, exist_ok=True)
    with open(os.path.join(ic_terms_dir, "index.html"), "w", encoding="utf-8") as f:
        f.write(terms_head + "\n" + terms_body)

    ic_contrib_dir = os.path.join("islamia-college", "contribute")
    os.makedirs(ic_contrib_dir, exist_ok=True)
    with open(os.path.join(ic_contrib_dir, "index.html"), "w", encoding="utf-8") as f:
        f.write(contribute_head + "\n" + contribute_body)

    ic_contributors_dir = os.path.join("islamia-college", "contributors")
    os.makedirs(ic_contributors_dir, exist_ok=True)
    shutil.copy2(os.path.join("contributors", "index.html"), os.path.join(ic_contributors_dir, "index.html"))

    ic_support_dir = os.path.join("islamia-college", "support")
    os.makedirs(ic_support_dir, exist_ok=True)
    shutil.copy2(os.path.join("support", "index.html"), os.path.join(ic_support_dir, "index.html"))

    ic_index_head = build_head(
        title="Islamia College of Science and Commerce · Past Papers & Syllabus",
        description="Download free previous year question papers and syllabus for Islamia College of Science and Commerce (ICSC) Srinagar.",
        canonical_url="https://examstash.online/islamia-college/",
        extra_meta='<script async crossorigin="anonymous" src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-1741354477413638"></script>\n'
    )
    ic_index_body = f"""<body class="is-home">
{HOME_HEADER_HTML}
<main>
{hero_sec}
{common_sec}
{browse_sec}
{empty_sec}
{hub_sec}
{HOME_FOOTER_HTML}
</main>
</body>
</html>"""
    with open(os.path.join("islamia-college", "index.html"), "w", encoding="utf-8") as f:
        f.write(ic_index_head + "\n" + ic_index_body)

    print("\nAll HTML pages generated successfully!")

if __name__ == "__main__":
    main()
