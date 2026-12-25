"""Strip every link that is not an ibm.com page, and every image, from a reply."""
import re
from urllib.parse import urlparse

_IMG_MD = re.compile(r"!\[[^\]]*\]\((?:[^()]|\([^()]*\))*\)|!\[[^\]]*\]\[[^\]]*\]")
_IMG_HTML = re.compile(r"<img\b[^>]*>", re.I)
_A_HTML = re.compile(r"<a\b[^>]*>(.*?)</a\s*>", re.I | re.S)
_LINK_MD = re.compile(r"\[([^\]]*)\]\(\s*<?((?:[^()\s>]|\([^()]*\))*)>?(?:\s+[^)]*)?\)")
_LINK_REF = re.compile(r"\[([^\]]*)\]\[[^\]]*\]")
_REF_DEF = re.compile(r"^[ ]{0,3}\[[^\]]+\]:.*$", re.M)
_BARE_URL = re.compile(r"(?:https?:)?//[^\s<>\"'\]\[]+|\bwww\.[^\s<>\"'\]\[]+", re.I)
_OTHER_TAG = re.compile(r"<(?!https?://)[a-zA-Z/!][^>]*>", re.I)


def is_ibm_url(url: str) -> bool:
    if re.search(r"[\s\\\x00-\x1f]", url):
        return False
    try:
        parts = urlparse(url)
        host = (parts.hostname or "").lower().rstrip(".")
    except ValueError:
        return False
    return parts.scheme in ("http", "https") and (host == "ibm.com" or host.endswith(".ibm.com"))


def sanitize_reply(text: str) -> str:
    text = _IMG_MD.sub("", text)
    text = _IMG_HTML.sub("", text)

    def md_link(m):
        return m.group(0) if is_ibm_url(m.group(2)) else m.group(1)

    text = _A_HTML.sub(lambda m: m.group(1), text)  # HTML anchors reduce to their text
    text = _LINK_MD.sub(md_link, text)
    text = _LINK_REF.sub(lambda m: m.group(1), text)  # target is unknowable here
    text = _REF_DEF.sub("", text)
    text = _BARE_URL.sub(lambda m: m.group(0) if is_ibm_url(m.group(0)) else "", text)
    return _OTHER_TAG.sub("", text)
