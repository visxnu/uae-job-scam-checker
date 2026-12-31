"""Check the links in a message by reading them only. No link is ever opened.

Adapted from my LinkLock project.
"""
import ipaddress
import re
from urllib.parse import urlparse

LINK = re.compile(r"(?:https?://|www\.)[^\s<>\"']+", re.I)
SHORTENERS = {
    "bit.ly", "tinyurl.com", "t.co", "goo.gl", "is.gd", "ow.ly", "cutt.ly",
    "rb.gy", "tiny.cc", "shorturl.at", "s.id",
}
BARE_SHORT_LINK = re.compile(
    r"(?<![\w./@-])(?:" + "|".join(re.escape(s) for s in sorted(SHORTENERS)) + r")/[\w-]+", re.I)
# Government names that a fake site may copy. The real sites end in .gov.ae.
GOVERNMENT_WORDS = {"mohre", "gdrfa", "uaepass", "dubaipolice", "tasheel"}


def is_disguised(link):
    """True when a link hides or imitates who owns it."""
    try:
        parts = urlparse(link if "://" in link else f"http://{link}")
        host = (parts.hostname or "").lower().rstrip(".")
    except ValueError:
        return True
    try:
        ipaddress.ip_address(host)
        return True  # numbers instead of a name
    except ValueError:
        pass
    official = host.endswith(".gov.ae") or host == "gov.ae"
    copies_government = bool(GOVERNMENT_WORDS & set(re.split(r"[.-]", host))) and not official
    # Everything before "@" is ignored by the browser, so it can hide the real site.
    return parts.username is not None or "xn--" in host or not host.isascii() or copies_government


def find_link_signs(text):
    """Yield (sign id, start, end) for each link that needs care."""
    for match in LINK.finditer(text):
        link = match.group().rstrip(".,;:!?)")
        end = match.start() + len(link)
        address = re.sub(r"^https?://", "", link, flags=re.I)
        host = re.split(r"[/?#]", address)[0].lower().removeprefix("www.")
        if is_disguised(link):
            yield "link_disguised", match.start(), end
        elif host in SHORTENERS:
            yield "link_short", match.start(), end
    for match in BARE_SHORT_LINK.finditer(text):
        yield "link_short", match.start(), match.end()
