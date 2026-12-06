"""Belépési pont: a forrásból szólistát készít a játék számára.

Használat:
    python scripts/run.py
    python scripts/run.py --txt --forras data/input/hp3.txt
    python scripts/run.py --kezd 18 --veg 24 --kimenet data/output/words.json
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

# A projekt gyökerét a keresési útvonalra tesszük, hogy az src csomag
# akkor is importálható legyen, ha a szkriptet máshonnan indítják.
GYOKER = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(GYOKER))

from src.load import forras_beolvas                       # noqa: E402
from src.process import (                                 # noqa: E402
    POTTER_NEVEK,
    POTTER_SZAVAK,
    fejezetcim_levagas,
    gyanus_maradvanyok,
    savok,
    sulyoz,
    szavak,
    szokoz_javitas,
)
from src.save import mentes, statisztika, szotar          # noqa: E402

ALAP_PDF = GYOKER / "books" / "J. K. Rowling - Harry Potter és az azkabani fogoly.pdf"
ALAP_KI = GYOKER / "data" / "output" / "words.json"

# A negyedik fejezet a 18. oldalon kezdődik, az ötödik a 25-en.
ALAP_KEZD, ALAP_VEG = 18, 24

# A fejezet címe — a cím szavai súlyozva kerülnek a listába.
FEJEZET_CIM = ["foltozott", "üst"]


def felepites(ut: Path, kezd: int | None, veg: int | None) -> dict:
    """A teljes feldolgozás: beolvasás -> tisztítás -> sávok -> szótár."""
    nyers = forras_beolvas(ut, kezd, veg)
    tiszta = szokoz_javitas(fejezetcim_levagas(nyers))

    lista = szavak(tiszta)

    # a fejezetcím szavai akkor is bekerüljenek, ha a törzsben nem voltak
    for cim in FEJEZET_CIM:
        if cim not in lista:
            lista.append(cim)

    # a kiemelt szavak közül csak azok, amik tényleg előfordulnak
    jelen_szavak = sorted(s for s in lista if s in POTTER_SZAVAK)
    jelen_nevek = sorted(s for s in lista if s in POTTER_NEVEK)

    # súlyozás: tárgyi szavak és nevek, külön súllyal
    s = savok(sulyoz(lista))

    maradvany = gyanus_maradvanyok(tiszta)
    if maradvany:
        print(f"figyelem: {len(set(maradvany))} gyanús szóköz-maradvány")
        for m in sorted(set(maradvany))[:10]:
            print(f"  {m!r}")

    return szotar(
        s,
        forras=(f"{ut.name} – {kezd}.–{veg}. oldal" if kezd else ut.name),
        meta={
            "oldalak": [kezd, veg] if kezd else None,
            "fejezet_cim": FEJEZET_CIM,
            "potter_szavak": jelen_szavak,
            # a nevek a megjelenítéshez kellenek: a játék nagy kezdőbetűvel
            # mutatja őket, az összehasonlítás viszont kisbetűs marad
            "nevek": jelen_nevek,
        },
    )


def main() -> int:
    p = argparse.ArgumentParser(description="Szólista készítése a Varázsvillantóhoz")
    p.add_argument("--forras", type=Path, default=ALAP_PDF, help="PDF vagy TXT útvonala")
    p.add_argument("--kezd", type=int, default=ALAP_KEZD, help="a fejezet első oldala (1-től)")
    p.add_argument("--veg", type=int, default=ALAP_VEG, help="az utolsó oldal, ami már NEM kell")
    p.add_argument("--kimenet", type=Path, default=ALAP_KI, help="hova kerüljön a words.json")
    p.add_argument("--txt", action="store_true", help="a forrás TXT, nem PDF")
    args = p.parse_args()

    if not args.forras.exists():
        print(f"hiba: nincs ilyen fájl: {args.forras}", file=sys.stderr)
        return 1

    kezd, veg = (None, None) if args.txt else (args.kezd, args.veg)
    adat = felepites(args.forras, kezd, veg)

    ut = mentes(args.kimenet, adat)
    print(statisztika(adat))
    print(f"Potter-szavak: {', '.join(adat['potter_szavak']) or '–'}")
    print(f"Nevek: {', '.join(adat['nevek']) or '–'}")
    print(f"kész: {ut}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
