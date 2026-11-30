from __future__ import annotations

import re

_COURTESY_PREFIX = re.compile(
    r"^(?:(?:ol[áa]|oi|bom dia|boa tarde|boa noite|por favor|por gentileza)"
    r"\s*[,!:]?\s+)*"
    r"(?:(?:voc[êe]\s+)?(?:pode|poderia|consegue|conseguiria)\s+(?:me\s+)?)?",
    re.IGNORECASE,
)
_COURTESY_SUFFIX = re.compile(r",?\s+por (?:favor|gentileza)[?!.]*$", re.IGNORECASE)


def strip_request_courtesy(request: str) -> str:
    """Remove cortesia nas bordas, preservando acentos, nomes e caminhos no pedido."""
    text = request.strip()
    if "\n" in text or "\r" in text:
        return text
    text = _COURTESY_PREFIX.sub("", text, count=1)
    return _COURTESY_SUFFIX.sub("", text).strip()
