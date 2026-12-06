"""Szövegtisztítás és szólista készítése sávokra bontva.

A PDF szövegrétege időnként szóközt szúr egy összetett szó belsejébe
(pl. "Abszol útra"). Ezeket a hibákat itt javítjuk, mert különben a
szólista nem létező szavakat tartalmazna.
"""
from __future__ import annotations

import re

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
# van. Jobb oldal: a helyes alak. Ez CSAK gépi hibajavítás — a könyv
# saját szóhasználatát nem érinti.
SZOKOZ_HIBAK: dict[str, str] = {
    # ide kerülnek a PDF-ből kinyert hibás alakok, ha előkerülnek
}

# --- könyv-specifikus szócserék ---------------------------------------------
# Ami nem PDF-hiba, hanem a szöveg sajátossága (fordítói szójáték,
# következetesen használt alak). Külön tábla, mert könyvenként eltér.
KONYV_CSEREK: dict[str, str] = {
    # 3. könyv: az "Abszol út" kocsmanév az Absolut vodka paródiája,
    # a 3. könyv szövegében "abszolút" alakban áll.
    "abszolút": "abszol út",
}

# Csak a fejezet megjelölése esik ki — a fejezetCÍM szavai nem,
# azokat inkább súlyozzuk.
ZAJ = {
    "negyedik", "fejezet",
    "oldal", "kötet", "kiadás",
}

# Jellegzetesen varázsvilági (tárgyi) szavak — nagyobb súllyal.
POTTER_SZAVAK = {
    "varázspálca", "varázsló", "varázslat", "boszorkány", "mugli",
    "seprű", "üst", "pergamen", "lúdtoll", "tinta", "bagoly",
    "talár", "roxfort", "roxmorts", "griffendél", "mardekár",
    "hugrabug", "hollóhát", "kviddics", "cikesz", "galleon",
    "sarló", "knút", "varázsige", "bűbáj", "foltozott", "üstökös",
}

# Szereplőnevek — kisebb súllyal, de gyakrabban elő, hogy kedvet adjanak.
# A halmaz kisbetűs, mert a szólista is kisbetűs; a deklarációt a
# .lower() végzi, ezért Nagybetűvel írhatók a könnyebb olvashatóságért.
POTTER_NEVEK = {s.lower() for s in {
    "Harry", "Harrynek", "Harrynél", "Harryt", "Harryért", "Harryre",
    "Harryvel", "Harrytől", "Harryben", "Harryhez", "Harryból", "Harryról",
    "Ron", "Ronnak", "Ront", "Ronnal", "Ronnál", "Ronért", "Ronhoz",
    "Rontól", "Ronról",
    "Hermione", "Hermionét", "Hermionénak", "Hermionéval", "Hermionénál",
    "Hermionéért", "Hermionétól", "Hermionéról",
    "Hagrid", "Hagridot", "Hagridnak", "Hagriddal", "Hagridnál",
    "Hagridért", "Hagridtól", "Hagridról",
}}

# Két súly: a tárgyi szavak erősebben, a nevek gyengébben.
SULY_POTTER = 4
SULY_NEV = 2

# A sávok alsó/felső korlátai betűszámban.
SAV_HATAROK = {
    "rovid": (2, 5),
    "kozepes": (6, 8),
    "hosszu": (9, 99),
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


def sulyoz(lista: list[str]) -> list[str]:
    """A kiemelt szavak többszörözése: tárgyi szavak erősebben, nevek gyengébben."""
    eredmeny: list[str] = []
    for szo in lista:
        eredmeny.append(szo)
        if szo in POTTER_SZAVAK:
            eredmeny.extend([szo] * (SULY_POTTER - 1))
        elif szo in POTTER_NEVEK:
            eredmeny.extend([szo] * (SULY_NEV - 1))
    return eredmeny


def savba(szo: str) -> str | None:
    """Egy szó sávja, vagy None, ha egyik sávba sem illik."""
    hossz = len(szo)
    for nev, (also, felso) in SAV_HATAROK.items():
        if also <= hossz <= felso:
            return nev
    return None


def savok(lista: list[str]) -> dict[str, list[str]]:
    """A szólista szétosztása rövid / közepes / hosszú sávra."""
    eredmeny: dict[str, list[str]] = {nev: [] for nev in SAV_HATAROK}
    for szo in lista:
        nev = savba(szo)
        if nev:
            eredmeny[nev].append(szo)
    return eredmeny


def gyanus_maradvanyok(szoveg: str) -> list[str]:
    """A javítás után maradt, valószínűleg szétszakadt összetett szavak."""
    utotagok = r"(?:út|útra|ház|fal|víz|köz|fény|tér|járó|szalon|bolt|posta)"
    return re.findall(rf"\b[{BETU}]{{2,6}}\s+{utotagok}\b", szoveg.lower())
