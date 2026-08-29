#!/usr/bin/env python3
"""
Tree-service GBP listing auditor:
- Website tech stack / builder / analytics / call tracking / hosting
- Maturity & spending-power scoring from GBP + site signals
- Per-listing markdown + aggregate summary JSON
"""

from __future__ import annotations

import concurrent.futures
import hashlib
import json
import re
import socket
import ssl
import time
import traceback
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional
from urllib.parse import urljoin, urlparse

import dns.resolver
import requests
import tldextract

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "raw" / "apify.json"
OUT_LISTINGS = ROOT / "listings"
OUT_RAW = ROOT / "raw" / "site_fetches"
OUT_SUMMARY = ROOT / "SUMMARY.md"
OUT_JSON = ROOT / "raw" / "audit_results.json"
OUT_AGG = ROOT / "raw" / "aggregate_stats.json"

USER_AGENT = (
    "Mozilla/5.0 (compatible; BusinessAuditBot/1.0; +https://example.local/audit) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
)
TIMEOUT = 18
MAX_BYTES = 1_800_000

# ---------------------------------------------------------------------------
# Detection signatures
# ---------------------------------------------------------------------------

BUILDERS = [
    ("Wix", [r"static\.wixstatic\.com", r"wix\.com", r"_wixCIDX", r"X-Wix-", r"wix-warmup"]),
    ("Squarespace", [r"squarespace\.com", r"static\.sqspcdn\.com", r"squarespace-cdn"]),
    ("Webflow", [r"webflow\.com", r"assets\.website-files\.com", r"wf-design-mode"]),
    ("WordPress", [r"wp-content/", r"wp-includes/", r"wordpress\.org", r"/wp-json/"]),
    ("GoDaddy Website Builder", [r"godaddysites\.com", r"img1\.wsimg\.com", r"websitebuilder"]),
    ("GoDaddy / Managed WP", [r"secureserver\.net", r"godaddy\.com/websites"]),
    ("Shopify", [r"cdn\.shopify\.com", r"myshopify\.com"]),
    ("Weebly", [r"weebly\.com", r"editmysite\.com"]),
    ("Duda", [r"duda\.co", r"cdn\.duda\.co", r"dmcdn\.net"]),
    ("UENI", [r"ueniweb\.com", r"ueni\.com"]),
    ("Jimdo", [r"jimdo\.com", r"jimdosite\.com"]),
    ("Carrd", [r"carrd\.co"]),
    ("Framer", [r"framer\.com", r"framercdn\.com"]),
    ("HubSpot CMS", [r"hs-scripts\.com", r"hs-analytics", r"hubspot"]),
    ("Drupal", [r"drupal\.js", r"sites/default/files", r"Drupal\.settings"]),
    ("Joomla", [r"/components/com_", r"joomla"]),
    ("Site123", [r"site123\.me", r"site123\.com"]),
    ("Bookmark", [r"bookmark\.com"]),
    ("Thryv", [r"thryv\.com", r"secure\.thryv"]),
    ("DexKnows / Superpages", [r"dexknows\.com", r"superpages\.com"]),
    ("Yelp Biz Site", [r"biz\.yelp\.com"]),
    ("Facebook Page", [r"^https?://(www\.)?(facebook|fb)\.com/"]),  # URL-level only; page HTML share links ignored
    ("Linktree", [r"linktr\.ee"]),
    ("Google Sites", [r"sites\.google\.com"]),
    ("Homestead", [r"homestead\.com"]),
    ("Network Solutions", [r"networksolutions\.com"]),
    ("Angi Leads / HomeAdvisor site", [r"homeadvisor\.com", r"angi\.com"]),
    ("Nextdoor", [r"nextdoor\.com"]),
    ("Custom / HTML", []),  # fallback handled separately
]

ANALYTICS = [
    (
        "Google Analytics 4",
        [
            r"googletagmanager\.com/gtag/js\?id=G-",
            r"""['\"]G-[A-Z0-9]{8,12}['\"]""",
            r"gtag\(\s*['\"]config['\"]\s*,\s*['\"]G-",
            r"google-analytics\.com/g/collect",
            r"measurement_id['\"]?\s*[:=]\s*['\"]G-",
        ],
    ),
    ("Google Tag Manager", [r"googletagmanager\.com/gtm\.js", r"GTM-[A-Z0-9]{4,}"]),
    ("Universal Analytics (legacy)", [r"UA-\d{4,}-\d+", r"google-analytics\.com/analytics\.js"]),
    (
        "Google Ads / Remarketing",
        [
            r"googleadservices\.com/pagead/conversion",
            r"""['\"]AW-\d{6,}['\"]""",
            r"gtag\(\s*['\"]config['\"]\s*,\s*['\"]AW-",
        ],
    ),
    (
        "Meta Pixel (Facebook)",
        [
            r"connect\.facebook\.net/.*/fbevents\.js",
            r"fbq\(\s*['\"]init['\"]",
            r"facebook\.com/tr\?id=",
        ],
    ),
    ("Microsoft Clarity", [r"clarity\.ms/tag/", r"clarity\.ms"]),
    ("Hotjar", [r"static\.hotjar\.com", r"hotjar\.com/c/hotjar-"]),
    ("Segment", [r"cdn\.segment\.com/analytics"]),
    ("Mixpanel", [r"cdn\.mxpnl\.com", r"mixpanel\.com/libs"]),
    ("TikTok Pixel", [r"analytics\.tiktok\.com/i18n/pixel", r"ttq\.load"]),
    ("Pinterest Tag", [r"pintrk\(", r"s\.pinimg\.com/ct"]),
    ("LinkedIn Insight", [r"snap\.licdn\.com/li\.lms-analytics", r"_linkedin_partner_id"]),
]

CALL_TRACKING = [
    ("CallRail", [r"cdn\.callrail\.com", r"js\.callrail\.com", r"callrail\.com/(swap|companies)", r"CallRail"]),
    ("CallTrackingMetrics", [r"calltrackingmetrics\.com", r"cdn\.calltrackingmetrics"]),
    ("WhatConverts", [r"whatconverts\.com"]),
    ("CallPage", [r"callpage\.io"]),
    ("DialogTech / Invoca", [r"invoca\.net", r"dialogtech"]),
    ("Marchex", [r"marchex\.io", r"vox\.io"]),
    ("ResponseTap", [r"responsetap\.com"]),
    ("Ringba", [r"ringba\.com"]),
]

CHAT_WIDGETS = [
    ("Tidio", [r"tidio\.co", r"code\.tidio"]),
    ("Intercom", [r"intercom\.io", r"widget\.intercom"]),
    ("Drift", [r"drift\.com", r"js\.driftt"]),
    ("LiveChat", [r"livechatinc\.com", r"cdn\.livechat"]),
    ("Tawk.to", [r"embed\.tawk\.to", r"tawk\.to"]),
    ("Crisp", [r"client\.crisp\.chat"]),
    ("HubSpot Chat", [r"js\.hs-scripts\.com", r"conversations-embed"]),
    ("Facebook Messenger Chat", [r"facebook\.com/customer_chat", r"fb-customerchat"]),
    ("Birdeye", [r"birdeye\.com"]),
    ("Podium", [r"podium\.com"]),
    ("Jobber Chat / Client Hub", [r"getjobber\.com", r"jobber\.com"]),
]

BOOKING_CRM = [
    ("Jobber", [r"getjobber\.com", r"jobberonline", r"clienthub\.jobber"]),
    ("Housecall Pro", [r"housecallpro\.com", r"pro\.housecall"]),
    ("ServiceTitan", [r"servicetitan\.com", r"servicetitan\."]),
    ("LawnPro / LMN", [r"golawnpro\.com", r"golmn\.com"]),
    ("Service Autopilot", [r"serviceautopilot\.com"]),
    ("Calendly", [r"assets\.calendly\.com", r"calendly\.com/widget"]),
    ("Acuity Scheduling", [r"acuityscheduling\.com"]),
    ("Square Appointments", [r"squareup\.com/appointments", r"square\.site"]),
    ("Bark.com", [r"bark\.com/embed", r"bark\.com/leads"]),
    ("Thumbtack", [r"thumbtack\.com/(profile|request)"]),
]

DIRECTORY_PRESENCE = [
    ("Angi / HomeAdvisor link", [r"angi\.com", r"homeadvisor\.com"]),
    ("Yelp link", [r"yelp\.com/biz"]),
    ("Nextdoor link", [r"nextdoor\.com"]),
    ("BBB link", [r"bbb\.org"]),
]

FORMS_EMAIL = [
    ("Gravity Forms", [r"gravityforms"]),
    ("Contact Form 7", [r"contact-form-7", r"wpcf7"]),
    ("WPForms", [r"wpforms"]),
    ("Typeform", [r"typeform\.com"]),
    ("JotForm", [r"jotform\.com"]),
    ("Formspree", [r"formspree\.io"]),
    ("Google Forms", [r"docs\.google\.com/forms"]),
    ("Mailchimp", [r"list-manage\.com", r"mailchimp\.com"]),
    ("Constant Contact", [r"constantcontact\.com"]),
]

SEO_AEO = [
    ("JSON-LD Schema", [r"application/ld\+json"]),
    ("Open Graph", [r'property=["\']og:']),
    ("LocalBusiness Schema", [r"LocalBusiness", r"TreeService", r"HomeAndConstructionBusiness"]),
    ("FAQ Schema", [r'"@type"\s*:\s*"FAQPage"']),
    ("Organization Schema", [r'"@type"\s*:\s*"Organization"']),
    ("Sitemap hint", [r"sitemap\.xml"]),
    ("robots.txt referenced", [r"robots\.txt"]),
]

HOSTING_HINTS = [
    ("Cloudflare", [r"cloudflare", r"cf-ray", r"__cf_bm"]),
    ("AWS / CloudFront", [r"cloudfront\.net", r"x-amz-", r"amazonaws\.com", r"awselb"]),
    ("Google Cloud / Firebase", [r"googleusercontent\.com", r"appspot\.com", r"firebase"]),
    ("Netlify", [r"netlify"]),
    ("Vercel", [r"vercel"]),
    ("WP Engine", [r"wpengine"]),
    ("SiteGround", [r"siteground"]),
    ("Bluehost", [r"bluehost"]),
    ("HostGator", [r"hostgator"]),
    ("DreamHost", [r"dreamhost"]),
    ("DigitalOcean", [r"digitalocean", r"ondigitalocean"]),
    ("Liquid Web", [r"liquidweb"]),
    ("Sucuri", [r"sucuri"]),
    ("Akamai", [r"akamai"]),
    ("Fastly", [r"fastly"]),
]

# Approximate monthly list pricing (USD) for cost modeling
PLATFORM_MONTHLY = {
    "Wix": (17, 45),
    "Squarespace": (16, 49),
    "Webflow": (14, 39),
    "WordPress": (8, 35),  # shared hosting + essentials
    "GoDaddy Website Builder": (10, 25),
    "GoDaddy / Managed WP": (12, 30),
    "Shopify": (29, 79),
    "Weebly": (10, 26),
    "Duda": (19, 59),
    "UENI": (0, 15),
    "Jimdo": (9, 23),
    "Carrd": (0, 19),
    "Framer": (5, 30),
    "HubSpot CMS": (15, 45),
    "Drupal": (15, 50),
    "Joomla": (10, 35),
    "Thryv": (100, 300),  # often bundled marketing
    "Google Sites": (0, 0),
    "Facebook Page": (0, 0),
    "Linktree": (0, 24),
    "Custom / HTML": (10, 80),
    "Unknown / Unreachable": (0, 0),
    "No Website": (0, 0),
}

ADDON_MONTHLY = {
    "CallRail": (45, 90),
    "CallTrackingMetrics": (30, 80),
    "WhatConverts": (30, 70),
    "Google Analytics 4": (0, 0),
    "Google Tag Manager": (0, 0),
    "Meta Pixel (Facebook)": (0, 0),
    "Microsoft Clarity": (0, 0),
    "Hotjar": (0, 39),
    "Tidio": (0, 29),
    "Tawk.to": (0, 19),
    "Birdeye": (100, 300),
    "Podium": (250, 400),
    "Jobber": (49, 249),
    "Housecall Pro": (49, 179),
    "ServiceTitan": (300, 500),
    "Calendly": (0, 16),
    "Mailchimp": (0, 30),
    "Domain + Email": (3, 12),
    "SSL / CDN baseline": (0, 10),
    "Google Business Profile boost / ads management proxy": (0, 200),
}


def match_any(text: str, patterns: list[str]) -> bool:
    for p in patterns:
        if re.search(p, text, re.I):
            return True
    return False


def detect_list(blob: str, catalog: list[tuple[str, list[str]]]) -> list[str]:
    found = []
    for name, pats in catalog:
        if pats and match_any(blob, pats):
            found.append(name)
    return found


def slugify(s: str) -> str:
    s = re.sub(r"[^\w\s-]", "", s.lower())
    s = re.sub(r"[-\s]+", "-", s).strip("-")
    return s[:80] or "listing"


def registrable_domain(url: str) -> Optional[str]:
    try:
        ext = tldextract.extract(url)
        if not ext.domain or not ext.suffix:
            return None
        return f"{ext.domain}.{ext.suffix}".lower()
    except Exception:
        return None


@dataclass
class SiteAudit:
    url: str
    final_url: Optional[str] = None
    status_code: Optional[int] = None
    reachable: bool = False
    error: Optional[str] = None
    title_tag: Optional[str] = None
    builder: str = "Unknown / Unreachable"
    builders_detected: list[str] = field(default_factory=list)
    analytics: list[str] = field(default_factory=list)
    call_tracking: list[str] = field(default_factory=list)
    chat: list[str] = field(default_factory=list)
    booking_crm: list[str] = field(default_factory=list)
    directory_presence: list[str] = field(default_factory=list)
    forms_email: list[str] = field(default_factory=list)
    seo_aeo: list[str] = field(default_factory=list)
    hosting_hints: list[str] = field(default_factory=list)
    dns_cname: list[str] = field(default_factory=list)
    dns_a: list[str] = field(default_factory=list)
    nameservers: list[str] = field(default_factory=list)
    mx_hosts: list[str] = field(default_factory=list)
    ssl_issuer: Optional[str] = None
    server_header: Optional[str] = None
    powered_by: Optional[str] = None
    has_https: bool = False
    has_phone_on_page: bool = False
    has_contact_form: bool = False
    has_blog: bool = False
    mobile_viewport: bool = False
    page_bytes: int = 0
    load_ms: Optional[int] = None
    monthly_cost_low: float = 0
    monthly_cost_high: float = 0
    cost_breakdown: dict = field(default_factory=dict)
    notes: list[str] = field(default_factory=list)


def dns_lookup(domain: str) -> dict[str, list[str]]:
    out = {"a": [], "cname": [], "ns": [], "mx": []}
    if not domain:
        return out
    resolver = dns.resolver.Resolver()
    resolver.lifetime = 4
    resolver.timeout = 3
    for rtype, key in [("A", "a"), ("CNAME", "cname"), ("NS", "ns"), ("MX", "mx")]:
        try:
            answers = resolver.resolve(domain, rtype)
            for r in answers:
                out[key].append(str(r).rstrip("."))
        except Exception:
            pass
    # also try www CNAME
    try:
        answers = resolver.resolve(f"www.{domain}", "CNAME")
        for r in answers:
            out["cname"].append(str(r).rstrip("."))
    except Exception:
        pass
    return out


def ssl_issuer_for(host: str) -> Optional[str]:
    try:
        ctx = ssl.create_default_context()
        with socket.create_connection((host, 443), timeout=5) as sock:
            with ctx.wrap_socket(sock, server_hostname=host) as ssock:
                cert = ssock.getpeercert()
                issuer = dict(x[0] for x in cert.get("issuer", []))
                return issuer.get("organizationName") or issuer.get("commonName")
    except Exception:
        return None


def estimate_costs(audit: SiteAudit) -> None:
    low, high = PLATFORM_MONTHLY.get(audit.builder, (10, 40))
    breakdown = {"Website platform / hosting": (low, high)}
    # domain+email baseline if real site
    if audit.builder not in ("No Website", "Unknown / Unreachable", "Facebook Page", "Google Sites", "UENI"):
        breakdown["Domain + business email (approx)"] = ADDON_MONTHLY["Domain + Email"]
    for item in audit.call_tracking:
        if item in ADDON_MONTHLY:
            breakdown[item] = ADDON_MONTHLY[item]
    for item in audit.chat:
        if item in ADDON_MONTHLY:
            breakdown[item] = ADDON_MONTHLY[item]
    for item in audit.booking_crm:
        if item in ADDON_MONTHLY:
            breakdown[item] = ADDON_MONTHLY[item]
    for item in audit.analytics:
        if item in ADDON_MONTHLY and ADDON_MONTHLY[item] != (0, 0):
            breakdown[item] = ADDON_MONTHLY[item]
    for item in audit.forms_email:
        if item in ADDON_MONTHLY:
            breakdown[item] = ADDON_MONTHLY[item]

    audit.cost_breakdown = {k: {"low": v[0], "high": v[1]} for k, v in breakdown.items()}
    audit.monthly_cost_low = sum(v[0] for v in breakdown.values())
    audit.monthly_cost_high = sum(v[1] for v in breakdown.values())


def audit_website(url: str) -> SiteAudit:
    audit = SiteAudit(url=url)
    if not url or not str(url).startswith(("http://", "https://")):
        audit.builder = "No Website"
        audit.error = "No valid website URL"
        estimate_costs(audit)
        return audit

    # Skip obvious social-only
    low = url.lower()
    if "facebook.com" in low or "fb.com" in low:
        audit.builder = "Facebook Page"
        audit.builders_detected = ["Facebook Page"]
        audit.reachable = True
        audit.notes.append("Website field points to Facebook, not a owned web property.")
        estimate_costs(audit)
        return audit
    if "sites.google.com" in low:
        audit.builder = "Google Sites"
        audit.builders_detected = ["Google Sites"]
        audit.reachable = True
        estimate_costs(audit)
        return audit

    session = requests.Session()
    session.headers.update(
        {
            "User-Agent": USER_AGENT,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.9",
        }
    )
    t0 = time.time()
    try:
        resp = session.get(url, timeout=TIMEOUT, allow_redirects=True, stream=True)
        content = b""
        for chunk in resp.iter_content(65536):
            content += chunk
            if len(content) >= MAX_BYTES:
                break
        audit.load_ms = int((time.time() - t0) * 1000)
        audit.status_code = resp.status_code
        audit.final_url = str(resp.url)
        audit.reachable = resp.status_code < 400
        audit.page_bytes = len(content)
        audit.has_https = str(resp.url).startswith("https://")
        audit.server_header = resp.headers.get("Server")
        audit.powered_by = resp.headers.get("X-Powered-By")
        headers_blob = "\n".join(f"{k}: {v}" for k, v in resp.headers.items())
        try:
            text = content.decode("utf-8", errors="ignore")
        except Exception:
            text = ""
        blob = headers_blob + "\n" + text

        # title
        m = re.search(r"<title[^>]*>(.*?)</title>", text, re.I | re.S)
        if m:
            audit.title_tag = re.sub(r"\s+", " ", m.group(1)).strip()[:200]

        audit.builders_detected = detect_list(blob, BUILDERS)
        # prioritize builder
        priority = [
            "Wix",
            "Squarespace",
            "Webflow",
            "Shopify",
            "UENI",
            "GoDaddy Website Builder",
            "Duda",
            "Thryv",
            "Framer",
            "Carrd",
            "Weebly",
            "Jimdo",
            "HubSpot CMS",
            "WordPress",
            "Drupal",
            "Joomla",
            "GoDaddy / Managed WP",
            "Google Sites",
            "Facebook Page",
            "Linktree",
        ]
        chosen = None
        for p in priority:
            if p in audit.builders_detected:
                chosen = p
                break
        if not chosen:
            if audit.reachable and text:
                chosen = "Custom / HTML"
                audit.builders_detected.append("Custom / HTML")
            else:
                chosen = "Unknown / Unreachable"
        audit.builder = chosen

        audit.analytics = detect_list(blob, ANALYTICS)
        audit.call_tracking = detect_list(blob, CALL_TRACKING)
        audit.chat = detect_list(blob, CHAT_WIDGETS)
        audit.booking_crm = detect_list(blob, BOOKING_CRM)
        audit.directory_presence = detect_list(blob, DIRECTORY_PRESENCE)
        audit.forms_email = detect_list(blob, FORMS_EMAIL)
        audit.seo_aeo = detect_list(blob, SEO_AEO)
        audit.hosting_hints = detect_list(blob + "\n" + (audit.server_header or ""), HOSTING_HINTS)

        audit.mobile_viewport = bool(re.search(r'name=["\']viewport["\']', text, re.I))
        audit.has_contact_form = bool(
            re.search(r"<form", text, re.I)
            or any(x in audit.forms_email for x in ("Contact Form 7", "WPForms", "Gravity Forms", "JotForm", "Typeform"))
        )
        audit.has_blog = bool(re.search(r"/blog|/news|wp-content", text, re.I))
        audit.has_phone_on_page = bool(
            re.search(r"(\+?1[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}", text)
        )

        # DNS / SSL
        domain = registrable_domain(audit.final_url or url)
        if domain:
            dns_info = dns_lookup(domain)
            audit.dns_a = dns_info["a"][:8]
            audit.dns_cname = dns_info["cname"][:8]
            audit.nameservers = dns_info["ns"][:8]
            audit.mx_hosts = dns_info["mx"][:8]
            # hosting from DNS
            dns_blob = " ".join(audit.dns_a + audit.dns_cname + audit.nameservers + audit.mx_hosts)
            for name, pats in HOSTING_HINTS:
                if match_any(dns_blob, pats) and name not in audit.hosting_hints:
                    audit.hosting_hints.append(name)
            # Cloudflare nameservers
            if any("cloudflare" in ns.lower() for ns in audit.nameservers):
                if "Cloudflare" not in audit.hosting_hints:
                    audit.hosting_hints.append("Cloudflare")
            if any("awsdns" in ns.lower() or "amazonaws" in ns.lower() for ns in audit.nameservers):
                if "AWS / CloudFront" not in audit.hosting_hints:
                    audit.hosting_hints.append("AWS / Route53 DNS")
            if any("domaincontrol" in ns.lower() or "godaddy" in ns.lower() for ns in audit.nameservers):
                if "GoDaddy DNS" not in audit.hosting_hints:
                    audit.hosting_hints.append("GoDaddy DNS")
            if any("wixdns" in ns.lower() for ns in audit.nameservers):
                if "Wix Hosting" not in audit.hosting_hints:
                    audit.hosting_hints.append("Wix Hosting")
            if any("squarespacedns" in ns.lower() or "squarespace" in ns.lower() for ns in audit.nameservers):
                if "Squarespace Hosting" not in audit.hosting_hints:
                    audit.hosting_hints.append("Squarespace Hosting")
            host = urlparse(audit.final_url or url).hostname
            if host and audit.has_https:
                audit.ssl_issuer = ssl_issuer_for(host)

        if not audit.seo_aeo:
            audit.notes.append("Little/no structured data or OG tags detected — weak AEO/SEO foundation.")
        if audit.reachable and not audit.analytics:
            audit.notes.append("No analytics/pixel detected — cannot measure lead sources.")
        if audit.reachable and not audit.call_tracking:
            audit.notes.append("No call tracking — phone leads from GBP/ads/website are indistinguishable.")

    except requests.RequestException as e:
        audit.error = str(e)[:300]
        audit.builder = "Unknown / Unreachable"
        audit.notes.append(f"Fetch failed: {audit.error}")
    except Exception as e:
        audit.error = f"{type(e).__name__}: {e}"[:300]
        audit.builder = "Unknown / Unreachable"
        audit.notes.append(f"Audit error: {audit.error}")

    estimate_costs(audit)
    return audit


# ---------------------------------------------------------------------------
# Business maturity / journey scoring
# ---------------------------------------------------------------------------

def maturity_profile(listing: dict, site: Optional[SiteAudit]) -> dict:
    reviews = listing.get("reviewsCount") or 0
    score = listing.get("totalScore") or 0
    claimed = listing.get("claimThisBusiness") is False  # scraper: False usually means already claimed
    has_site = bool(listing.get("website"))
    photos = listing.get("imagesCount") or 0
    hours = bool(listing.get("openingHours"))
    categories = listing.get("categories") or []
    temp_closed = bool(listing.get("temporarilyClosed"))

    points = 0
    reasons = []

    if claimed:
        points += 10
        reasons.append("GBP appears claimed")
    else:
        reasons.append("GBP may be unclaimed — weak ownership signal")

    if has_site:
        points += 15
        reasons.append("Has website URL on GBP")
    else:
        reasons.append("No website on GBP — digital storefront missing")

    if reviews == 0:
        reasons.append("Zero reviews — new, inactive, or not collecting social proof")
    elif reviews < 5:
        points += 5
        reasons.append("Very few reviews (<5) — early-stage reputation")
    elif reviews < 25:
        points += 12
        reasons.append("Modest review base (5–24)")
    elif reviews < 100:
        points += 20
        reasons.append("Solid local review base (25–99)")
    elif reviews < 400:
        points += 28
        reasons.append("Strong review engine (100–399)")
    else:
        points += 35
        reasons.append("Market-leading review volume (400+)")

    if score and score >= 4.7 and reviews >= 10:
        points += 8
        reasons.append(f"High rating ({score}) with meaningful volume")
    elif score and score < 3.8 and reviews >= 5:
        points -= 5
        reasons.append(f"Below-average rating ({score}) — reputation risk")

    if photos >= 20:
        points += 6
        reasons.append("Active photo presence on GBP")
    elif photos >= 5:
        points += 3
    elif photos == 0:
        reasons.append("No GBP photos")

    if hours:
        points += 4
        reasons.append("Hours published")

    if len(categories) > 1:
        points += 3
        reasons.append("Multiple GBP categories — broader service positioning")

    if temp_closed:
        points -= 15
        reasons.append("Temporarily closed at scrape time")

    site_signals = []
    if site and site.reachable:
        points += 8
        site_signals.append(f"Website reachable ({site.builder})")
        if site.analytics:
            points += 6
            site_signals.append("Analytics/pixels present — measuring traffic")
        if site.call_tracking:
            points += 10
            site_signals.append("Call tracking present — growth/marketing sophistication")
        if site.booking_crm:
            points += 10
            site_signals.append(f"Field-service/CRM tooling signals: {', '.join(site.booking_crm)}")
        if site.chat:
            points += 4
            site_signals.append("Live chat / messaging widget")
        if "LocalBusiness Schema" in site.seo_aeo or "JSON-LD Schema" in site.seo_aeo:
            points += 5
            site_signals.append("Structured data / AEO-ready markup present")
        if site.builder in ("Wix", "Squarespace", "Webflow", "WordPress", "Duda"):
            points += 3
            site_signals.append("Professional builder platform in use")
        if site.builder in ("UENI", "Facebook Page", "Google Sites", "Linktree"):
            points -= 5
            site_signals.append("Placeholder / directory-style web presence")
            reasons.append("Website is thin / directory-style — low digital investment")
        if site.monthly_cost_high >= 150:
            points += 6
            site_signals.append("Higher stack spend suggests intentional growth investment")
    elif has_site:
        reasons.append("Website listed but unreachable/failed audit")

    # Normalize to 0-100ish
    maturity_score = max(0, min(100, points))

    if maturity_score < 20:
        stage = "Nascent / Opportunistic"
        intent = "Likely side hustle, brand-new, or survival-mode operator. Low digital investment."
        offer_posture = "Free trial / done-for-you starter GBP + one-page site. Heavy discount. Payment plan."
        spending_power = "Very Low ($0–$75/mo discretionary digital)"
    elif maturity_score < 40:
        stage = "Emerging Local"
        intent = "Operating locally; may want more leads but has not systematized marketing."
        offer_posture = "Starter website + GBP cleanup + basic call tracking. Soft payment plan. Modest discount for annual."
        spending_power = "Low ($50–$200/mo)"
    elif maturity_score < 60:
        stage = "Established Operator"
        intent = "Serious ongoing business; investing some dollars in presence; likely receptive to ROI tools."
        offer_posture = "Full website + CallRail + review automation + CRM light. Standard pricing; trial on ads add-on."
        spending_power = "Moderate ($150–$500/mo)"
    elif maturity_score < 80:
        stage = "Growth-Oriented"
        intent = "Actively competing for share; already using tools or high review volume; open to ads/CRM."
        offer_posture = "Premium package: site redesign, multi-location tracking, Meta/Google ads, Jobber/HCP integrations."
        spending_power = "High ($400–$1,500/mo)"
    else:
        stage = "Scaled / Market Leader"
        intent = "Dominant local brand; sophisticated ops likely; buy outcomes not DIY."
        offer_posture = "Enterprise retainers: ads management, multi-channel attribution, ERP/finance reporting, white-glove."
        spending_power = "Very High ($1,000–$5,000+/mo including ads)"

    return {
        "maturity_score": maturity_score,
        "stage": stage,
        "growth_intent": intent,
        "offer_posture": offer_posture,
        "spending_power": spending_power,
        "reasons": reasons,
        "site_signals": site_signals,
        "gbp_claimed_likely": claimed,
    }


def recommend_services(listing: dict, site: Optional[SiteAudit], maturity: dict) -> list[str]:
    recs = []
    stage = maturity["stage"]
    if not listing.get("website") or (site and site.builder in ("UENI", "Facebook Page", "Google Sites", "Unknown / Unreachable", "No Website")):
        recs.append("Launch a real owned website (not Facebook/UENI) with LocalBusiness schema + click-to-call.")
    if site and site.reachable and not site.analytics:
        recs.append("Install GA4 + GTM for baseline measurement.")
    if site and site.reachable and not site.call_tracking:
        recs.append("Add CallRail (or CTM) to attribute phone leads across GBP, ads, and website.")
    if (listing.get("reviewsCount") or 0) < 25:
        recs.append("Review generation workflow (SMS after jobs) to accelerate social proof.")
    if listing.get("claimThisBusiness") is True:
        recs.append("Claim and fully optimize Google Business Profile immediately.")
    if (listing.get("imagesCount") or 0) < 10:
        recs.append("Photo package: before/after tree work for GBP and site.")
    if stage in ("Established Operator", "Growth-Oriented", "Scaled / Market Leader"):
        recs.append("Paid acquisition readiness: Google Local Services Ads + Meta lead ads with conversion tracking.")
        recs.append("Field service CRM (Jobber / Housecall Pro) if not already present.")
    if stage in ("Growth-Oriented", "Scaled / Market Leader"):
        recs.append("Lightweight ERP/finance: job costing, crew utilization, recurring maintenance routes.")
        recs.append("AEO content hub: storm-prep FAQs, species guides, city landing pages with FAQ schema.")
    if site and "JSON-LD Schema" not in (site.seo_aeo or []) and site.reachable:
        recs.append("Add LocalBusiness + FAQ schema for SEO/AEO visibility in AI answers and Maps.")
    if not recs:
        recs.append("Maintain and instrument: attribution, creative testing, and ops automation.")
    return recs[:8]


def external_enrichment_notes(listing: dict) -> dict:
    """
    Best-effort enrichment guidance + inferred signals from GBP data.
    Live Angi/SOS scrapes are opportunistic; we record search URLs and
    infer longevity proxies from review volume / profile richness.
    """
    name = listing.get("title") or ""
    city = listing.get("city") or ""
    state = listing.get("state") or "New Mexico"
    phone = listing.get("phoneUnformatted") or listing.get("phone") or ""
    address = listing.get("address") or ""

    angi_q = requests.utils.quote(f"{name} {city} {state} tree service")
    ha_q = requests.utils.quote(f"{name} {city} tree")
    sos_q = requests.utils.quote(name)
    yelp_q = requests.utils.quote(f"{name} {city}")
    bbb_q = requests.utils.quote(f"{name} {city} {state}")

    reviews = listing.get("reviewsCount") or 0
    # Heuristic tenure proxy (not a legal filing date)
    if reviews >= 400:
        tenure_proxy = "Likely 8–20+ years in market (high review accumulation)"
        tenure_band = "mature"
    elif reviews >= 100:
        tenure_proxy = "Likely 4–12 years in market"
        tenure_band = "established"
    elif reviews >= 25:
        tenure_proxy = "Likely 2–6 years in market"
        tenure_band = "developing"
    elif reviews >= 5:
        tenure_proxy = "Likely 0–3 years or low-review operator"
        tenure_band = "young"
    else:
        tenure_proxy = "Unknown / very new / inactive online reputation"
        tenure_band = "unknown"

    llc_hint = bool(re.search(r"\b(LLC|L\.L\.C|Inc|Incorporated|Corp|Co\.)\b", name, re.I))

    return {
        "tenure_proxy": tenure_proxy,
        "tenure_band": tenure_band,
        "entity_name_suggests_formal_entity": llc_hint,
        "research_links": {
            "angi_search": f"https://www.angi.com/search?query={angi_q}",
            "homeadvisor_search": f"https://www.homeadvisor.com/c.html?q={ha_q}",
            "yelp_search": f"https://www.yelp.com/search?find_desc={yelp_q}&find_loc={requests.utils.quote(city + ', ' + state)}",
            "bbb_search": f"https://www.bbb.org/search?find_text={bbb_q}&find_type=Business",
            "nm_sos_search": f"https://enterprise.sos.nm.gov/search/business" if "New Mexico" in state or not listing.get("state") else f"https://www.google.com/search?q={sos_q}+secretary+of+state+business+filing",
            "google_sos_query": f"https://www.google.com/search?q={sos_q}+{requests.utils.quote(state)}+business+filing+LLC",
            "google_maps": listing.get("url"),
        },
        "phone": phone,
        "address": address,
        "notes": [
            "Secretary of State filing dates should be verified via the linked SOS search (automated SOS portals often block bots).",
            "Angi/HomeAdvisor presence typically indicates paid lead-gen spend ($50–$300+/lead historically) — a strong growth-intent signal if active.",
            "Formal entity naming (LLC/Inc) correlates with higher seriousness but is not proof of longevity.",
        ],
    }


def missing_components_for(site: Optional[SiteAudit], listing: dict) -> list[str]:
    missing = []
    if not listing.get("website"):
        missing.append("Owned website")
        return missing + ["Analytics", "Call tracking", "CRM/booking", "Structured data / AEO", "Review automation"]
    if not site or not site.reachable:
        missing.append("Reachable / performant website")
        return missing
    if not site.analytics:
        missing.append("Analytics (GA4/GTM)")
    if not site.call_tracking:
        missing.append("Call tracking / attribution")
    if not site.booking_crm:
        missing.append("Field-service CRM / online booking")
    if not site.chat:
        missing.append("Messaging / chat / text-to-lead")
    if "JSON-LD Schema" not in site.seo_aeo and "LocalBusiness Schema" not in site.seo_aeo:
        missing.append("LocalBusiness / FAQ schema (SEO+AEO)")
    if not site.has_https:
        missing.append("HTTPS")
    if not site.mobile_viewport:
        missing.append("Mobile viewport / responsive meta")
    return missing


def render_markdown(listing: dict, site: Optional[SiteAudit], maturity: dict, enrich: dict, recs: list[str]) -> str:
    title = listing.get("title") or "Unknown"
    lines = []
    lines.append(f"# {title}")
    lines.append("")
    lines.append(f"_Generated: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}_")
    lines.append("")
    lines.append("## Snapshot")
    lines.append("")
    lines.append(f"| Field | Value |")
    lines.append(f"|---|---|")
    lines.append(f"| Business | {title} |")
    lines.append(f"| Category | {listing.get('categoryName')} |")
    lines.append(f"| Address | {listing.get('address') or '—'} |")
    lines.append(f"| City / State | {listing.get('city') or '—'}, {listing.get('state') or '—'} |")
    lines.append(f"| Phone | {listing.get('phone') or '—'} |")
    lines.append(f"| Website | {listing.get('website') or '**None listed**'} |")
    lines.append(f"| Google rating | {listing.get('totalScore') or '—'} ({listing.get('reviewsCount') or 0} reviews) |")
    lines.append(f"| Photos on GBP | {listing.get('imagesCount') or 0} |")
    lines.append(f"| GBP claimable (unclaimed?) | {listing.get('claimThisBusiness')} |")
    lines.append(f"| Temporarily closed | {listing.get('temporarilyClosed')} |")
    lines.append(f"| Place ID | `{listing.get('placeId')}` |")
    lines.append(f"| Maps URL | {listing.get('url')} |")
    lines.append("")

    lines.append("## Business Journey & Maturity")
    lines.append("")
    lines.append(f"- **Maturity score:** {maturity['maturity_score']} / 100")
    lines.append(f"- **Stage:** {maturity['stage']}")
    lines.append(f"- **Growth intent read:** {maturity['growth_intent']}")
    lines.append(f"- **Relative spending power:** {maturity['spending_power']}")
    lines.append(f"- **Recommended offer posture:** {maturity['offer_posture']}")
    lines.append(f"- **Tenure proxy:** {enrich['tenure_proxy']}")
    lines.append(f"- **Formal entity name hint (LLC/Inc):** {enrich['entity_name_suggests_formal_entity']}")
    lines.append("")
    lines.append("### Evidence / signals")
    for r in maturity["reasons"]:
        lines.append(f"- {r}")
    for r in maturity.get("site_signals") or []:
        lines.append(f"- {r}")
    lines.append("")

    lines.append("## Website Technology Audit")
    lines.append("")
    if not listing.get("website"):
        lines.append("No website listed on the Google Business Profile.")
        lines.append("")
        lines.append("**Implication:** This business is likely relying solely on GBP, word-of-mouth, or 3rd-party marketplaces. Highest-ROI first offer is usually a simple owned site + call tracking + review loop.")
    elif site:
        lines.append(f"| Check | Result |")
        lines.append(f"|---|---|")
        lines.append(f"| URL audited | {site.url} |")
        lines.append(f"| Final URL | {site.final_url or '—'} |")
        lines.append(f"| Reachable | {site.reachable} (HTTP {site.status_code}) |")
        lines.append(f"| Page title | {site.title_tag or '—'} |")
        lines.append(f"| **Website builder / CMS** | **{site.builder}** |")
        lines.append(f"| Builders detected | {', '.join(site.builders_detected) or '—'} |")
        lines.append(f"| Analytics / pixels | {', '.join(site.analytics) or 'None detected'} |")
        lines.append(f"| Call tracking | {', '.join(site.call_tracking) or 'None detected'} |")
        lines.append(f"| Chat / messaging | {', '.join(site.chat) or 'None detected'} |")
        lines.append(f"| Booking / CRM signals | {', '.join(site.booking_crm) or 'None detected'} |")
        lines.append(f"| Directory presence links | {', '.join(site.directory_presence) or 'None detected'} |")
        lines.append(f"| Forms / email tools | {', '.join(site.forms_email) or 'None detected'} |")
        lines.append(f"| SEO / AEO signals | {', '.join(site.seo_aeo) or 'None detected'} |")
        lines.append(f"| Hosting hints | {', '.join(site.hosting_hints) or 'Unclear'} |")
        lines.append(f"| Nameservers | {', '.join(site.nameservers) or '—'} |")
        lines.append(f"| DNS A | {', '.join(site.dns_a) or '—'} |")
        lines.append(f"| DNS CNAME | {', '.join(site.dns_cname) or '—'} |")
        lines.append(f"| MX | {', '.join(site.mx_hosts) or '—'} |")
        lines.append(f"| SSL issuer | {site.ssl_issuer or '—'} |")
        lines.append(f"| Server header | {site.server_header or '—'} |")
        lines.append(f"| HTTPS | {site.has_https} |")
        lines.append(f"| Mobile viewport | {site.mobile_viewport} |")
        lines.append(f"| Contact form present | {site.has_contact_form} |")
        lines.append(f"| Phone on page | {site.has_phone_on_page} |")
        lines.append(f"| Approx page weight | {site.page_bytes:,} bytes |")
        lines.append(f"| Load (TTFB+body) | {site.load_ms} ms |" if site.load_ms else "| Load | — |")
        if site.error:
            lines.append(f"| Error | {site.error} |")
        lines.append("")
        lines.append("### Estimated current monthly web/tool spend (approx)")
        lines.append("")
        lines.append(f"**Range: ${site.monthly_cost_low:.0f} – ${site.monthly_cost_high:.0f} / month**")
        lines.append("")
        lines.append("| Component | Low | High |")
        lines.append("|---|---:|---:|")
        for k, v in site.cost_breakdown.items():
            lines.append(f"| {k} | ${v['low']} | ${v['high']} |")
        lines.append("")
        lines.append("_Estimates use public list pricing bands for detected tools; actual negotiated rates vary. Does not include ad spend._")
        lines.append("")
        if site.notes:
            lines.append("### Audit notes")
            for n in site.notes:
                lines.append(f"- {n}")
            lines.append("")
        # Why they chose this stack
        lines.append("### Why this stack (interpretation)")
        lines.append("")
        why = {
            "Wix": "Fast DIY launch, templates, built-in hosting — common for trades who want independence without a developer.",
            "Squarespace": "Design-forward templates with simple editor; less plugin chaos than WordPress.",
            "Webflow": "Higher design control; often indicates agency-built or more brand-conscious owner.",
            "WordPress": "Flexible/cheap hosting ecosystem; ubiquitous among SMBs and local agencies.",
            "GoDaddy Website Builder": "Often purchased with domain in one cart — convenience over capability.",
            "UENI": "Free/cheap GBP microsite — signals minimal investment, not a real marketing site.",
            "Facebook Page": "Social presence mistaken for a website — high dependency on Meta distribution.",
            "Google Sites": "Zero-cost placeholder; usually not a serious lead engine.",
            "Duda": "Often white-labeled by agencies/marketing companies for local service businesses.",
            "Thryv": "Bundled SMB marketing suite — indicates willingness to pay for managed marketing.",
            "Custom / HTML": "Could be agency-built static, older hand-coded, or niche host; inspect further for maintenance risk.",
            "Unknown / Unreachable": "Site down, blocking bots, or misconfigured DNS — itself a sales opening.",
            "No Website": "No owned digital property on file.",
        }
        lines.append(why.get(site.builder, "See detections above."))
        lines.append("")

    lines.append("## Gaps & Recommended Capabilities")
    lines.append("")
    missing = missing_components_for(site, listing)
    if missing:
        lines.append("**Missing / weak components:**")
        for m in missing:
            lines.append(f"- {m}")
        lines.append("")
    lines.append("**Suggested next offers (matched to maturity):**")
    for r in recs:
        lines.append(f"- {r}")
    lines.append("")

    lines.append("## Third-Party & Filing Research")
    lines.append("")
    lines.append("Use these links to verify Angi/HomeAdvisor presence, BBB, and Secretary of State entity age:")
    lines.append("")
    for k, v in enrich["research_links"].items():
        if v:
            lines.append(f"- **{k}:** {v}")
    lines.append("")
    for n in enrich["notes"]:
        lines.append(f"- _{n}_")
    lines.append("")

    lines.append("## Operational Opportunity (Tree Service Specific)")
    lines.append("")
    lines.append("- Storm-response landing pages + call tracking by campaign (GBP vs LSA vs Meta).")
    lines.append("- Crew dispatch + estimate follow-up automation to reduce same-day missed calls.")
    lines.append("- Recurring pruning/maintenance memberships — needs CRM + invoicing, not just a brochure site.")
    lines.append("- Before/after photo pipeline from field phones → GBP/website (saves office admin time).")
    lines.append("")

    if listing.get("additionalInfo"):
        lines.append("## GBP Additional Info")
        lines.append("")
        lines.append("```json")
        lines.append(json.dumps(listing.get("additionalInfo"), indent=2)[:2000])
        lines.append("```")
        lines.append("")

    if listing.get("openingHours"):
        lines.append("## Hours")
        lines.append("")
        for h in listing["openingHours"]:
            lines.append(f"- {h.get('day')}: {h.get('hours')}")
        lines.append("")

    lines.append("## Raw Identifiers")
    lines.append("")
    lines.append(f"- CID: `{listing.get('cid')}`")
    lines.append(f"- FID: `{listing.get('fid')}`")
    lines.append(f"- kgmid: `{listing.get('kgmid')}`")
    lines.append(f"- scrapedAt: `{listing.get('scrapedAt')}`")
    lines.append("")
    return "\n".join(lines)


def main():
    OUT_LISTINGS.mkdir(parents=True, exist_ok=True)
    OUT_RAW.mkdir(parents=True, exist_ok=True)

    listings = json.loads(RAW.read_text())
    # stable unique by placeId
    by_id = {}
    for L in listings:
        by_id[L["placeId"]] = L
    listings = list(by_id.values())
    listings.sort(key=lambda x: ((x.get("reviewsCount") or 0) * -1, x.get("title") or ""))

    print(f"Loaded {len(listings)} unique listings")
    with_sites = [L for L in listings if L.get("website")]
    print(f"With websites: {len(with_sites)}")

    # Audit websites concurrently
    site_results: dict[str, SiteAudit] = {}
    urls = []
    for L in with_sites:
        urls.append((L["placeId"], L["website"]))

    def job(item):
        pid, url = item
        try:
            return pid, audit_website(url)
        except Exception as e:
            a = SiteAudit(url=url, error=str(e), builder="Unknown / Unreachable")
            estimate_costs(a)
            return pid, a

    print("Auditing websites...")
    done = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=24) as ex:
        futs = [ex.submit(job, u) for u in urls]
        for fut in concurrent.futures.as_completed(futs):
            pid, audit = fut.result()
            site_results[pid] = audit
            done += 1
            if done % 25 == 0 or done == len(urls):
                print(f"  {done}/{len(urls)} sites audited")

    # Build per-listing outputs
    all_rows = []
    builder_counter = Counter()
    analytics_counter = Counter()
    call_counter = Counter()
    chat_counter = Counter()
    crm_counter = Counter()
    hosting_counter = Counter()
    stage_counter = Counter()
    cost_lows = []
    cost_highs = []
    missing_counter = Counter()

    index_lines = ["# Listing Audit Index", "", f"Total listings: {len(listings)}", ""]
    index_lines.append("| # | Business | Stage | Score | Reviews | Builder | Est. $/mo | File |")
    index_lines.append("|---:|---|---|---:|---:|---|---|---|")

    for i, L in enumerate(listings, 1):
        site = site_results.get(L["placeId"])
        if not L.get("website"):
            site = SiteAudit(url="", builder="No Website")
            estimate_costs(site)
        maturity = maturity_profile(L, site if L.get("website") else None)
        enrich = external_enrichment_notes(L)
        recs = recommend_services(L, site if L.get("website") else None, maturity)
        md = render_markdown(L, site if L.get("website") else site, maturity, enrich, recs)

        slug = slugify(L.get("title") or L["placeId"])
        fname = f"{i:03d}-{slug}.md"
        (OUT_LISTINGS / fname).write_text(md, encoding="utf-8")

        builder_counter[site.builder if site else "No Website"] += 1
        stage_counter[maturity["stage"]] += 1
        if site and L.get("website"):
            for a in site.analytics:
                analytics_counter[a] += 1
            for a in site.call_tracking:
                call_counter[a] += 1
            for a in site.chat:
                chat_counter[a] += 1
            for a in site.booking_crm:
                crm_counter[a] += 1
            for a in site.hosting_hints:
                hosting_counter[a] += 1
            if site.reachable:
                cost_lows.append(site.monthly_cost_low)
                cost_highs.append(site.monthly_cost_high)
        for m in missing_components_for(site if L.get("website") else None, L):
            missing_counter[m] += 1

        index_lines.append(
            f"| {i} | {L.get('title')} | {maturity['stage']} | {maturity['maturity_score']} | "
            f"{L.get('reviewsCount') or 0} | {site.builder if site else '—'} | "
            f"${site.monthly_cost_low:.0f}–{site.monthly_cost_high:.0f} | [{fname}](listings/{fname}) |"
        )

        all_rows.append(
            {
                "placeId": L["placeId"],
                "title": L.get("title"),
                "city": L.get("city"),
                "state": L.get("state"),
                "website": L.get("website"),
                "reviewsCount": L.get("reviewsCount") or 0,
                "totalScore": L.get("totalScore"),
                "builder": site.builder if site else None,
                "analytics": site.analytics if site else [],
                "call_tracking": site.call_tracking if site else [],
                "chat": site.chat if site else [],
                "booking_crm": site.booking_crm if site else [],
                "directory_presence": site.directory_presence if site else [],
                "hosting_hints": site.hosting_hints if site else [],
                "seo_aeo": site.seo_aeo if site else [],
                "monthly_cost_low": site.monthly_cost_low if site else 0,
                "monthly_cost_high": site.monthly_cost_high if site else 0,
                "maturity_score": maturity["maturity_score"],
                "stage": maturity["stage"],
                "spending_power": maturity["spending_power"],
                "file": fname,
                "site_audit": asdict(site) if site else None,
                "maturity": maturity,
                "enrichment": enrich,
                "recommendations": recs,
            }
        )

    (ROOT / "INDEX.md").write_text("\n".join(index_lines) + "\n", encoding="utf-8")
    OUT_JSON.write_text(json.dumps(all_rows, indent=2), encoding="utf-8")

    agg = {
        "total_listings": len(listings),
        "with_website": sum(1 for L in listings if L.get("website")),
        "without_website": sum(1 for L in listings if not L.get("website")),
        "builders": dict(builder_counter.most_common()),
        "analytics": dict(analytics_counter.most_common()),
        "call_tracking": dict(call_counter.most_common()),
        "chat": dict(chat_counter.most_common()),
        "booking_crm": dict(crm_counter.most_common()),
        "hosting": dict(hosting_counter.most_common()),
        "stages": dict(stage_counter.most_common()),
        "missing_components": dict(missing_counter.most_common()),
        "cost_reachable_count": len(cost_lows),
        "cost_low_avg": sum(cost_lows) / len(cost_lows) if cost_lows else 0,
        "cost_high_avg": sum(cost_highs) / len(cost_highs) if cost_highs else 0,
        "cost_low_median": sorted(cost_lows)[len(cost_lows) // 2] if cost_lows else 0,
        "cost_high_median": sorted(cost_highs)[len(cost_highs) // 2] if cost_highs else 0,
    }
    OUT_AGG.write_text(json.dumps(agg, indent=2), encoding="utf-8")
    print(json.dumps(agg, indent=2))
    print("Done generating listing markdowns.")


if __name__ == "__main__":
    main()
