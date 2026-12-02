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

# A PDF-ből kinyert szövegben előforduló tipikus szóköz-hibák.
# Bal oldal: ahogy a PDF-ben van. Jobb oldal: a helyes alak.
SZOKOZ_HIBAK = {
    "abszol út": "abszolút",
    "abszol útra": "abszolútra",
}

# Csak a fejezet megjelölése esik ki — a fejezetCÍM szavai nem,
# azokat inkább súlyozzuk (lásd SULYOZOTT alább).
ZAJ = {
    "negyedik", "fejezet",
    "oldal", "kötet", "kiadás",
}

# Jellegzetesen varázsvilági szavak. Amelyik közülük előfordul a
# fejezetben, azt a szólista többször tartalmazza, így gyakrabban kerül
# elő a játékban. A kis-nagybetű nem számít (a szöveg kisbetűs).
POTTER_SZAVAK = {
    "varázspálca", "varázsló", "varázslat", "boszorkány", "mugli",
    "seprű", "üst", "pergamen", "lúdtoll", "tinta", "bagoly",
    "talár", "roxfort", "roxmorts", "griffendél", "mardekár",
    "hugrabug", "hollóhát", "kviddics", "cikesz", "galleon",
    "sarló", "knút", "varázsige", "bűbáj", "foltozott", "üstökös",
}

# Ennyivel kerül be többször egy súlyozott szó (1 = nincs súlyozás).
SULY = 4

# A sávok alsó/felső korlátai betűszámban.
SAV_HATAROK = {
    "rovid": (2, 5),
    "kozepes": (6, 8),
    "hosszu": (9, 99),
}


def szokoz_javitas(szoveg: str) -> str:
    """A PDF tipikus szóköz-hibáinak javítása egész szóra illesztve.

    A hosszabb kulcsot előbb cseréljük, hogy a rövidebb ne egye meg a
    hosszabb elejét.
    """
    for hibas in sorted(SZOKOZ_HIBAK, key=len, reverse=True):
        helyes = SZOKOZ_HIBAK[hibas]
        szoveg = re.sub(
            rf"\b{re.escape(hibas)}\b",
            helyes,
            szoveg,
            flags=re.IGNORECASE,
        )
    return szoveg


def fejezetcim_levagas(szoveg: str) -> str:
    """A fejezetcím megjelölésének eltávolítása a szöveg elejéről."""
    return szoveg.replace("Negyedik fejezet", " ")


def van_maganhangzo(szo: str) -> bool:
    """Van-e a szóban magyar magánhangzó."""
    return any(betu in MAGANHANGZO for betu in szo)


def szavak(szoveg: str, egyedi: bool = True) -> list[str]:
    """A szöveg szavai kisbetűvel, csak betűkből álló tokenek.

    A sorrend megmarad (első előfordulás szerint), a duplikátumok
    kiesnek, ha az egyedi be van kapcsolva.
    """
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
    """A Potter-szavak és a fejezetcím szavai többszörözés a listában.

    A szólista sorrendjét nem bántjuk; csak megismételjük a kiemelt
    szavakat, így a játék véletlen húzásánál nagyobb eséllyel jönnek elő.
    """
    eredmeny: list[str] = []
    for szo in lista:
        eredmeny.append(szo)
        if szo in POTTER_SZAVAK:
            eredmeny.extend([szo] * (SULY - 1))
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
    """A javítás után maradt, valószínűleg szétszakadt összetett szavak.

    Azokat a párokat adja vissza, ahol egy rövid szó után egy ismert
    összetételi utótag áll — ezeket érdemes kézzel átnézni.
    """
    utotagok = r"(?:út|útra|ház|fal|víz|köz|fény|tér|járó|szalon|bolt|posta)"
    return re.findall(rf"\b[{BETU}]{{2,6}}\s+{utotagok}\b", szoveg.lower())
