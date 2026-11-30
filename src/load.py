"""Forrás beolvasása: PDF (szövegréteggel) vagy TXT.

A PDF-ből oldalanként olvasunk. A fejezetet oldalszám alapján vágjuk ki,
mert a PDF szövegrétege nem jelöl fejezethatárt megbízhatóan.
"""
from __future__ import annotations

from pathlib import Path

import pdfplumber


def pdf_oldalak(ut: str | Path) -> list[str]:
    """A PDF minden oldalának szövege, a PDF egyesével olvasva."""
    ut = Path(ut)
    if not ut.exists():
        raise FileNotFoundError(f"nincs ilyen fájl: {ut}")

    oldalak: list[str] = []
    with pdfplumber.open(ut) as pdf:
        for oldal in pdf.pages:
            oldalak.append(oldal.extract_text() or "")
    return oldalak


def pdf_fejezet(ut: str | Path, kezd: int, veg: int) -> str:
    """A PDF megadott oldaltartománya egy szövegként.

    kezd és veg 1-től számolt oldalszám. A veg oldal már nincs benne.
    """
    oldalak = pdf_oldalak(ut)
    if kezd < 1 or kezd > veg:
        raise ValueError(f"értelmetlen oldaltartomány: {kezd}..{veg}")
    return "\n".join(oldalak[kezd - 1: min(veg, len(oldalak))])


def txt_beolvas(ut: str | Path) -> str:
    """TXT beolvasása UTF-8-ban. Ha nem UTF-8, latin-2-vel próbálkozik."""
    ut = Path(ut)
    if not ut.exists():
        raise FileNotFoundError(f"nincs ilyen fájl: {ut}")

    nyers = ut.read_bytes()
    for kodolas in ("utf-8", "cp1250", "latin-2"):
        try:
            return nyers.decode(kodolas)
        except UnicodeDecodeError:
            continue
    return nyers.decode("utf-8", errors="replace")


def forras_beolvas(ut: str | Path, kezd: int | None = None, veg: int | None = None) -> str:
    """PDF vagy TXT beolvasása a kiterjesztés alapján.

    PDF-nél a kezd/veg oldalszámok adják a fejezetet. TXT-nél a teljes
    fájlt olvassuk, és a fejezetet a hívó vágja ki, ha kell.
    """
    ut = Path(ut)
    if ut.suffix.lower() == ".pdf":
        if kezd is None or veg is None:
            raise ValueError("PDF-hez meg kell adni a kezdő és záró oldalt")
        return pdf_fejezet(ut, kezd, veg)
    return txt_beolvas(ut)
