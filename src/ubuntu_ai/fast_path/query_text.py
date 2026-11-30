from __future__ import annotations

import re
import unicodedata

_PREFIX = re.compile(
    r"^(?:(?:bom dia|boa tarde|boa noite|ola|oi|por favor|por gentileza) )+"
    r"(?:(?:voce )?(?:pode|poderia|consegue|conseguiria) (?:me )?)?"
    r"|^(?:voce )?(?:pode|poderia|consegue|conseguiria) (?:me )?"
)
_SUFFIX = re.compile(r" (?:por favor|por gentileza)$")
_QUESTION_INTRO = re.compile(
    r"^(?:me )?(?:diga|diz|dizer|informe|informar|mostre|mostrar) "
    r"(?=(?:qual|quais|quanto|quanta|quantos|quantas|que|como) )"
)


def normalize_query(value: str) -> str:
    """Normaliza somente texto de consulta, sem modificar argumentos de execução."""
    text = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode().lower()
    text = " ".join(re.sub(r"[^a-z0-9\s]", " ", text).split())
    text = _SUFFIX.sub("", _PREFIX.sub("", text))
    return _QUESTION_INTRO.sub("", text)
