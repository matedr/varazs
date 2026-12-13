"""A szólista mentése JSON-ba, a játék által olvasható formában."""
from __future__ import annotations

import json
from pathlib import Path


def szotar(
    savok: dict[str, list[str]],
    forras: str = "",
    meta: dict | None = None,
) -> dict:
    """A mentendő szótár összeállítása.

    A játék ezt a formátumot várja: a három sáv kulcsa (rovid, kozepes,
    hosszu) plusz a súlyozáshoz használt listák (nevek_fontos,
    jelen_tulajdon, jelen_koz).
    """
    ki = {
        "forras": forras,
        "rovid": list(savok.get("rovid", [])),
        "kozepes": list(savok.get("kozepes", [])),
        "hosszu": list(savok.get("hosszu", [])),
    }
    if meta:
        ki.update(meta)
    return ki


def mentes(ut: str | Path, adat: dict) -> Path:
    """A szótár kiírása UTF-8-ban, olvasható tördeléssel."""
    ut = Path(ut)
    ut.parent.mkdir(parents=True, exist_ok=True)
    ut.write_text(
        json.dumps(adat, ensure_ascii=False, indent=1),
        encoding="utf-8",
    )
    return ut


def betolt(ut: str | Path) -> dict:
    """A szólista visszaolvasása."""
    return json.loads(Path(ut).read_text(encoding="utf-8"))


def statisztika(adat: dict) -> str:
    """Rövid összegzés a szólistáról, kiíráshoz."""
    sorok = []
    for nev in ("rovid", "kozepes", "hosszu"):
        v = adat.get(nev, [])
        sorok.append(f"  {nev:8s} {len(v):4d}  {', '.join(v[:6])}")
    for nev in ("nevek_fontos", "jelen_tulajdon", "jelen_koz"):
        v = adat.get(nev, [])
        sorok.append(f"  {nev:14s} {len(v):3d}  {', '.join(v[:6])}")
    return "\n".join(sorok)
