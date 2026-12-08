"""
Rule-based risk analyzer for URLs and messages.
This is the core logic - transparent, explainable rules.
"""
import re
from datetime import datetime
from urllib.parse import urlparse
from typing import List

from app.models.schemas import RiskLevel, RiskFactor, URLScanResponse, MessageScanResponse


# Suspicious TLDs often used for phishing
SUSPICIOUS_TLDS = {
    "tk", "ml", "ga", "cf", "gq", "xyz", "top", "club", "online",
    "site", "space", "website", "info", "biz", "work", "click",
    "link", "download", "stream", "review", "account", "security"
}

# URL shorteners (can hide destination)
URL_SHORTENERS = {
    "bit.ly", "tinyurl.com", "goo.gl", "t.co", "ow.ly", "is.gd",
    "buff.ly", "adf.ly", "shorte.st", "cutt.ly", "rb.gy", "shorturl.at"
}

# Suspicious keywords in URLs
SUSPICIOUS_KEYWORDS = [
    "login", "signin", "verify", "account", "update", "confirm",
    "secure", "security", "bank", "paypal", "amazon", "microsoft",
    "apple", "google", "facebook", "instagram", "twitter", "linkedin",
    "password", "credential", "wallet", "crypto", "bitcoin", "ethereum"
]

# Brand names commonly spoofed
BRAND_NAMES = [
    "paypal", "amazon", "microsoft", "apple", "google", "facebook",
    "instagram", "twitter", "linkedin", "netflix", "spotify", "github",
    "dropbox", "adobe", "chase", "wellsfargo", "bankofamerica", "citibank"
]

# Suspicious patterns in messages
MESSAGE_SUSPICIOUS_PATTERNS = [
    (r"(?i)urgent|immediate|act now|limited time", "Creates false urgency"),
    (r"(?i)verify your account|confirm your identity", "Requests credential verification"),
    (r"(?i)click here|click the link|tap here", "Directs to click a link"),
    (r"(?i)suspended|locked|closed|restricted", "Threatens account action"),
    (r"(?i)congratulations|you won|prize|winner|lottery", "Fake prize notification"),
    (r"(?i)bitcoin|crypto|wallet|investment|guaranteed return", "Crypto/financial scam"),
    (r"(?i)irs|tax refund|social security|government", "Government impersonation"),
    (r"(?i)shipping|delivery|package|tracking", "Fake delivery notification"),
]


def calculate_risk_level(score: int) -> RiskLevel:
    """Convert numeric score to risk level."""
    if score >= 80:
        return RiskLevel.CRITICAL
    elif score >= 60:
        return RiskLevel.HIGH
    elif score >= 40:
        return RiskLevel.MEDIUM
    elif score >= 20:
        return RiskLevel.LOW
    return RiskLevel.SAFE


def analyze_url(url: str) -> URLScanResponse:
    """
    Analyze a URL for risk factors using transparent rules.
    Returns a structured response with plain-language explanations.
    """
    parsed = urlparse(url)
    hostname = parsed.hostname or ""
    path = parsed.path
    query = parsed.query

    risk_factors: List[RiskFactor] = []
    score = 0

    # 1. Check for IP address instead of domain
    ip_pattern = r"^\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}$"
    if re.match(ip_pattern, hostname):
        risk_factors.append(RiskFactor(
            name="IP Address Used",
            description="The URL uses a raw IP address instead of a domain name. Legitimate sites rarely do this.",
            severity="high"
        ))
        score += 30

    # 2. Check for suspicious TLD
    tld = hostname.split(".")[-1].lower() if "." in hostname else ""
    if tld in SUSPICIOUS_TLDS:
        risk_factors.append(RiskFactor(
            name="Suspicious Top-Level Domain",
            description=f"The domain uses '.{tld}' which is commonly associated with spam and phishing sites.",
            severity="medium"
        ))
        score += 15

    # 3. Check for URL shortener
    if hostname.lower() in URL_SHORTENERS:
        risk_factors.append(RiskFactor(
            name="URL Shortener Detected",
            description="URL shorteners hide the true destination. Attackers use them to mask malicious links.",
            severity="medium"
        ))
        score += 20

    # 4. Check for suspicious keywords in full URL
    url_lower = url.lower()
    found_keywords = [kw for kw in SUSPICIOUS_KEYWORDS if kw in url_lower]
    if found_keywords:
        risk_factors.append(RiskFactor(
            name="Suspicious Keywords in URL",
            description=f"The URL contains words like '{', '.join(found_keywords[:3])}' which are often used in phishing attempts to mimic legitimate sites.",
            severity="medium"
        ))
        score += 10 * min(len(found_keywords), 3)

    # 5. Check for brand name in subdomain (not main domain)
    # e.g., paypal.phishersite.com vs paypal.com
    domain_parts = hostname.split(".")
    if len(domain_parts) >= 3:
        subdomain = ".".join(domain_parts[:-2])
        main_domain = ".".join(domain_parts[-2:])
        for brand in BRAND_NAMES:
            if brand in subdomain.lower() and brand not in main_domain.lower():
                risk_factors.append(RiskFactor(
                    name="Brand Name in Subdomain",
                    description=f"The URL appears to use '{brand}' in a subdomain (e.g., {brand}.example.com) rather than the actual domain. This is a common spoofing technique.",
                    severity="high"
                ))
                score += 25
                break

    # 6. Check for excessive subdomains
    if len(domain_parts) > 4:
        risk_factors.append(RiskFactor(
            name="Excessive Subdomains",
            description="The URL has an unusually high number of subdomains, which can be used to create deceptive URLs.",
            severity="low"
        ))
        score += 10

    # 7. Check for @ symbol (userinfo in URL - deprecated but still works)
    if "@" in url:
        risk_factors.append(RiskFactor(
            name="Userinfo in URL",
            description="The URL contains '@' which can be used to disguise the true destination (e.g., http://legitimate.com@malicious.com).",
            severity="high"
        ))
        score += 25

    # 8. Check for very long URL
    if len(url) > 150:
        risk_factors.append(RiskFactor(
            name="Unusually Long URL",
            description="Very long URLs can hide malicious parameters or be used to obscure the true destination.",
            severity="low"
        ))
        score += 5

    # 9. Check for HTTP (not HTTPS)
    if parsed.scheme == "http":
        risk_factors.append(RiskFactor(
            name="Insecure HTTP Connection",
            description="The URL uses HTTP instead of HTTPS, meaning the connection is not encrypted.",
            severity="medium"
        ))
        score += 10

    # Cap score at 100
    score = min(score, 100)
    risk_level = calculate_risk_level(score)

    # Generate plain-language summary
    if risk_level == RiskLevel.SAFE:
        summary = "This URL appears safe based on our checks. No obvious risk factors detected."
    elif risk_level == RiskLevel.LOW:
        summary = "This URL has minor risk indicators. Exercise normal caution."
    elif risk_level == RiskLevel.MEDIUM:
        summary = "This URL has several suspicious characteristics. Be cautious and verify independently before proceeding."
    elif risk_level == RiskLevel.HIGH:
        summary = "This URL shows strong signs of being malicious. Avoid clicking and do not enter any personal information."
    else:
        summary = "This URL is highly likely to be a phishing or malware link. Do not click under any circumstances."

    return URLScanResponse(
        url=url,
        risk_level=risk_level,
        risk_score=score,
        risk_factors=risk_factors,
        summary=summary,
        scanned_at=datetime.utcnow().isoformat() + "Z"
    )


def analyze_message(text: str) -> MessageScanResponse:
    """
    Analyze a message/text for social engineering indicators.
    """
    risk_factors: List[RiskFactor] = []
    score = 0

    for pattern, description in MESSAGE_SUSPICIOUS_PATTERNS:
        matches = re.findall(pattern, text)
        if matches:
            risk_factors.append(RiskFactor(
                name=description,
                description=f"Message contains language that {description.lower()}: '{matches[0]}'",
                severity="medium"
            ))
            score += 15

    # Check for URLs in message
    urls = re.findall(r"https?://[^\s]+", text)
    if urls:
        risk_factors.append(RiskFactor(
            name="Contains Links",
            description=f"Message contains {len(urls)} link(s). Links in unsolicited messages are a common attack vector.",
            severity="medium"
        ))
        score += 10 * min(len(urls), 3)

    # Check for all caps (shouting)
    if len(text) > 20 and sum(1 for c in text if c.isupper()) / len(text) > 0.5:
        risk_factors.append(RiskFactor(
            name="Excessive Capitalization",
            description="Message uses excessive capitalization, a common tactic to create urgency or fear.",
            severity="low"
        ))
        score += 10

    score = min(score, 100)
    risk_level = calculate_risk_level(score)

    if risk_level == RiskLevel.SAFE:
        summary = "This message doesn't show obvious social engineering signs."
    elif risk_level == RiskLevel.LOW:
        summary = "This message has minor concerning elements. Stay alert."
    elif risk_level == RiskLevel.MEDIUM:
        summary = "This message shows signs of social engineering. Verify through official channels before acting."
    elif risk_level == RiskLevel.HIGH:
        summary = "This message is likely a scam or phishing attempt. Do not click links or provide information."
    else:
        summary = "This message is almost certainly a malicious attempt. Delete and report it."

    return MessageScanResponse(
        risk_level=risk_level,
        risk_score=score,
        risk_factors=risk_factors,
        summary=summary,
        scanned_at=datetime.utcnow().isoformat() + "Z"
    )