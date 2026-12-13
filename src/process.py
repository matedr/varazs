"""Szövegtisztítás és szólista készítése sávokra bontva.

A PDF szövegrétege időnként szóközt szúr egy összetett szó belsejébe
(pl. "Abszol útra"). Ezeket a hibákat itt javítjuk, mert különben a
szólista nem létező szavakat tartalmazna.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

# A magyar ábécé betűi — az ékezetesek is szó alkotórészének számítanak,
# így a "varázsló" egy szó marad, nem esik ketté.
BETU = "A-Za-zÁÉÍÓÖŐÚÜŰáéíóöőúüű"
SZO_RE = re.compile(rf"[{BETU}]+")

# Magyar magánhangzók. Ha egy szóban egy sincs, az biztosan nem magyar szó
# (mr, mrs, ms, dr, st és társaik) — ezek kiesnek.
MAGANHANGZO = set("aáeéiíoóöőuúüű")

# --- PDF-kinyerési hibák javítása -------------------------------------------
# A PDF a karaktereket pozíció szerint rakja le, ezért időnként extra
# szóköz kerül egy összetett szó belsejébe. Bal oldal: ahogy a PDF-ben
# van. Jobb oldal: a helyes alak. Ez CSAK gépi hibajavítás.
SZOKOZ_HIBAK: dict[str, str] = {
    # ide kerülnek a PDF-ből kinyert hibás alakok, ha előkerülnek
}

# --- könyv-specifikus szócserék ---------------------------------------------
# Ami nem PDF-hiba, hanem a szöveg sajátossága (fordítói szójáték,
# következetesen használt alak). Külön tábla, mert könyvenként eltér.
#
# SZÁNDÉKOSAN ÜRES: az "abszolút" -> "abszol út" csere szétszakította a
# szót (abszol + út külön került a listába), mert a szó-kinyerés a
# cserét követi. A szöveg helyességét nem javítjuk — a helyesírási
# gyanút a gyanus_maradvanyok() jelzi, azt kézzel nézzük át.
KONYV_CSEREK: dict[str, str] = {}

# Csak a fejezet megjelölése esik ki — a fejezetCÍM szavai nem.
ZAJ = {
    "negyedik", "fejezet",
    "oldal", "kötet", "kiadás",
}

# A sávok alsó/felső korlátai betűszámban.
SAV_HATAROK = {
    "rovid": (2, 5),
    "kozepes": (6, 8),
    "hosszu": (9, 99),
}

# A fix szólista helye a projekthez képest (data/szavak.json).
ALAP_SZAVAK = Path(__file__).resolve().parent.parent / "data" / "szavak.json"


def fix_listak(ut: str | Path | None = None) -> dict[str, list[str]]:
    """A fix szólista betöltése (nevek_fontos, szavak_tulajdon, szavak_koz).

    A fájl kézzel szerkesztett, fejezetenként bővül. A listákban
    Nagybetű is lehet (nevek), ezért itt kisbetűsítünk — a szólista
    ugyanis végig kisbetűs.
    """
    ut = Path(ut) if ut else ALAP_SZAVAK
    if not ut.exists():
        return {"nevek_fontos": [], "szavak_tulajdon": [], "szavak_koz": []}

    adat = json.loads(ut.read_text(encoding="utf-8"))
    return {
        nev: sorted({s.lower() for s in adat.get(nev, [])})
        for nev in ("nevek_fontos", "szavak_tulajdon", "szavak_koz")
    }


def _csere(szoveg: str, tabla: dict[str, str]) -> str:
    """Egy csere-tábla alkalmazása egész szóra illesztve.

    A hosszabb kulcsot előbb cseréljük, hogy a rövidebb ne egye meg a
    hosszabb elejét. A határok miatt nem vág félbe szavakat.
    """
    for kulcs in sorted(tabla, key=len, reverse=True):
        szoveg = re.sub(
            rf"\b{re.escape(kulcs)}\b",
            tabla[kulcs],
            szoveg,
            flags=re.IGNORECASE,
        )
    return szoveg


def szokoz_javitas(szoveg: str) -> str:
    """PDF-kinyerési hibák és könyv-specifikus cserék alkalmazása."""
    szoveg = _csere(szoveg, SZOKOZ_HIBAK)
    szoveg = _csere(szoveg, KONYV_CSEREK)
    return szoveg


def fejezetcim_levagas(szoveg: str) -> str:
    """A fejezetcím megjelölésének eltávolítása a szöveg elejéről."""
    return szoveg.replace("Negyedik fejezet", " ")


def van_maganhangzo(szo: str) -> bool:
    """Van-e a szóban magyar magánhangzó."""
    return any(betu in MAGANHANGZO for betu in szo)


def szavak(szoveg: str, egyedi: bool = True) -> list[str]:
    """A szöveg szavai kisbetűvel, csak betűkből álló tokenek."""
    talalatok = SZO_RE.findall(szoveg.lower())

    latott: set[str] = set()
    eredmeny: list[str] = []
    for szo in talalatok:
        if len(szo) < 2:
            continue
        if szo in ZAJ:
            continue
        if not van_maganhangzo(szo):
            continue
        if egyedi:
            if szo in latott:
                continue
            latott.add(szo)
        eredmeny.append(szo)
    return eredmeny


def jelenlevok(
    lista: list[str],
    keszlet: set[str],
    max_hossz: int | None = None,
) -> list[str]:
    """A listából azok, amik TÉNYLEG előfordulnak az adott szövegben.

    max_hossz: a szó betűhosszának felső korlátja. A jelen_tulajdon
    listánál a rövid sávba beengedjük a 6 betűsöket is, mert a nevek
    és a helyszínek java 6 betű.
    """
    talalat = sorted({s.lower() for s in lista} & keszlet)
    if max_hossz is not None:
        talalat = [s for s in talalat if len(s) <= max_hossz]
    return talalat


def savba(szo: str) -> str | None:
    """Egy szó sávja, vagy None, ha egyik sávba sem illik."""
    hossz = len(szo)
    for nev, (also, felso) in SAV_HATAROK.items():
        if also <= hossz <= felso:
            return nev
    return None


def savok(lista: list[str]) -> dict[str, list[str]]:
    """A szólista szétosztása rövid / közepes / hosszú sávra.

    Az egyedi szavak kerülnek a sávokba — a súlyozást már a játék
    végzi (valószínűségekkel), ezért a lista itt nem ismétlődik.
    """
    eredmeny: dict[str, list[str]] = {nev: [] for nev in SAV_HATAROK}
    for szo in sorted(set(lista)):
        nev = savba(szo)
        if nev:
            eredmeny[nev].append(szo)
    return eredmeny


def sav_hatar(szo: str) -> tuple[str, int]:
    """Egy szó sávja és betűhossza — a játék súlyozásához."""
    return savba(szo) or "hosszu", len(szo)


def gyanus_maradvanyok(szoveg: str) -> list[str]:
    """A javítás után maradt, valószínűleg szétszakadt összetett szavak."""
    utotagok = r"(?:út|útra|ház|fal|víz|köz|fény|tér|járó|szalon|bolt|posta)"
    return re.findall(rf"\b[{BETU}]{{2,6}}\s+{utotagok}\b", szoveg.lower())
