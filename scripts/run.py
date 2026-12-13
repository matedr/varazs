"""Belépési pont: a forrásból szólistát készít a játék számára.

Használat:
    python scripts/run.py
    python scripts/run.py --fejezet 4
    python scripts/run.py --txt --forras data/input/hp3.txt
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
    fejezetcim_levagas,
    fix_listak,
    gyanus_maradvanyok,
    jelenlevok,
    savok,
    szavak,
    szokoz_javitas,
)
from src.save import mentes, statisztika, szotar          # noqa: E402

ALAP_PDF = GYOKER / "books" / "J. K. Rowling - Harry Potter és az azkabani fogoly.pdf"
ALAP_KI = GYOKER / "data" / "output" / "words.json"

# A fejezetek oldalhatárai (1-től számolt kezdőoldal, a záró oldal
# már a következő fejezeté). A PDF szövegrétege nem jelöl fejezethatárt,
# ezért kézzel egyszer megállapítva.
FEJEZETEK: dict[int, tuple[int, int]] = {
    1: (1, 5), 2: (6, 10), 3: (11, 17), 4: (18, 24), 5: (25, 34),
    6: (35, 44), 7: (45, 50), 8: (51, 58), 9: (59, 65), 10: (66, 75),
    11: (76, 84), 12: (85, 91), 13: (92, 97), 14: (98, 106),
    15: (107, 114), 16: (115, 121), 17: (122, 127), 18: (128, 130),
    19: (131, 138), 20: (139, 141), 21: (142, 152), 22: (153, 160),
}

# A fejezet címe — a cím szavai súlyozva kerülnek a listába.
FEJEZET_CIMEK: dict[int, list[str]] = {
    4: ["foltozott", "üst"],
}


def felepites(ut: Path, kezd: int | None, veg: int | None, fejezet: int = 4) -> dict:
    """A teljes feldolgozás: beolvasás -> tisztítás -> sávok -> szótár."""
    nyers = forras_beolvas(ut, kezd, veg)
    tiszta = szokoz_javitas(fejezetcim_levagas(nyers))

    lista = szavak(tiszta)
    keszlet = set(lista)

    # a fejezetcím szavai akkor is bekerüljenek, ha a törzsben nem voltak
    cim = FEJEZET_CIMEK.get(fejezet, [])
    for szo in cim:
        if szo not in keszlet:
            lista.append(szo)
            keszlet.add(szo)

    # a fix szólista betöltése és szűrése erre a fejezetre
    fix = fix_listak()
    nf = jelenlevok(fix["nevek_fontos"], keszlet)
    # a jelen_tulajdon-nál a 6 betűsök is jönnek (nevek, helyszínek)
    jt = jelenlevok(fix["szavak_tulajdon"], keszlet, max_hossz=6)
    jk = jelenlevok(fix["szavak_koz"], keszlet)

    maradvany = gyanus_maradvanyok(tiszta)
    if maradvany:
        print(f"figyelem: {len(set(maradvany))} gyanús szóköz-maradvány")
        for m in sorted(set(maradvany))[:10]:
            print(f"  {m!r}")

    return szotar(
        savok(lista),
        forras=(f"{ut.name} – {fejezet}. fejezet ({kezd}.–{veg}. oldal)"
                if kezd else ut.name),
        meta={
            "fejezet": fejezet,
            "oldalak": [kezd, veg] if kezd else None,
            "fejezet_cim": cim,
            # a súlyozást a játék végzi, ezekkel a listákkal
            "nevek_fontos": nf,
            "jelen_tulajdon": jt,
            # a jelen_tulajdon felső határa betűben (a rövid sáv 2-5,
            # ide a 6 betűsök is bejönnek)
            "jelen_tulajdon_max": 6,
            "jelen_koz": jk,
        },
    )


def main() -> int:
    p = argparse.ArgumentParser(description="Szólista készítése a Varázsvillantóhoz")
    p.add_argument("--forras", type=Path, default=ALAP_PDF, help="PDF vagy TXT útvonala")
    p.add_argument("--fejezet", type=int, default=4, help="melyik fejezet (a határok beépítve)")
    p.add_argument("--kezd", type=int, default=None, help="a fejezet első oldala (felülírja)")
    p.add_argument("--veg", type=int, default=None, help="az utolsó oldal (felülírja)")
    p.add_argument("--kimenet", type=Path, default=ALAP_KI, help="hova kerüljön a words.json")
    p.add_argument("--txt", action="store_true", help="a forrás TXT, nem PDF")
    args = p.parse_args()

    if not args.forras.exists():
        print(f"hiba: nincs ilyen fájl: {args.forras}", file=sys.stderr)
        return 1

    kezd, veg = args.kezd, args.veg
    if args.txt:
        kezd, veg = None, None
    elif kezd is None or veg is None:
        if args.fejezet not in FEJEZETEK:
            print(f"hiba: ismeretlen fejezet: {args.fejezet}", file=sys.stderr)
            return 1
        kezd, veg = FEJEZETEK[args.fejezet]

    adat = felepites(args.forras, kezd, veg, args.fejezet)

    ut = mentes(args.kimenet, adat)
    print(statisztika(adat))
    print(f"kész: {ut}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
