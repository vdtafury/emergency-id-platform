import re

_ARABIC_DIACRITICS = re.compile(r"[\u0617-\u061A\u064B-\u0652]")
_ALEF_VARIANTS = re.compile(r"[إأآا]")


def normalize_arabic(text: str) -> str:
    """
    Basic Arabic text normalization for Track 02 (NLP):
    strips diacritics, unifies Alef/Taa Marbuta/Yaa, and collapses whitespace.
    """
    text = _ARABIC_DIACRITICS.sub("", text)
    text = _ALEF_VARIANTS.sub("ا", text)
    text = text.replace("ة", "ه").replace("ى", "ي")
    return " ".join(text.strip().split())
