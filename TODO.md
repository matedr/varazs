# Varázsvillantó – teendők

## Kész

- [x] HTML játék (villantás, pontozás, combo)
- [x] PDF → szólista feldolgozás (4. fejezet)
- [x] Magánhangzó nélküli szavak kiszűrése
- [x] Potter-szavak súlyozása
- [x] Kilépés gomb + Esc
- [x] Seprűnevek a villantási szinteknél
- [x] Gyereknevek a szóhossz-sávokon

## Következő

- [?] Billentyű-keresés mérése (reakcióidő + gépelési idő külön)
- [ ] Mikrofon (Web Speech API, hu-HU)
- [?] Roxfort kontúr háttérkép (kép feltöltése után)
- [ ] Több fejezet kezelése (fejezetválasztó a beállításoknál)
- [ ] Potter-szavak listájának bővítése
- [ ] Eredmények fájlba írása (kis szerver, data/output/scores.json)

## Hibák

- [x] Hibás szó esetén a helyes csak nagyon rövid ideig látszik
- [x] Hibás szó esetén a helyes már elég hosszú ideig látszik, de elolvasása(?) után nem enged tovább
- [x] Egy elhibázott ékezet: csak fele pont?
- [x] Az eredményeket kétszer írja ki
- [x] Több Potter-es szó (a súly növelése? bővítés rövid szavakkal is, ha találtatik?)
- [x] A Vége alatt ottmarad az utolsó beírt szó
- [x] "percyre", "arthur"
- [x] Magánhangzó tévesztés: csak az i←→í, o←→ó, ö←→ő, u←→ú, ü←→ű cserék és nagybetűs párjaik megengedettek
- [ ] A villanás közben nem lehet elkezdeni gépelni
- [ ] Ha nem jött össze elég egyedi szó, véletlenszerű-e a pótlás? (startGame())
- [ ] Hang javítása
- [ ] TOVABBI_NEVEK ragozás, áthelyezés a szavak.json-ba
- [ ] Átnevezés words, szavak -> szavak_fejezet, szavak_konyv?
- [ ] Szavak egyezése: csak min(len())-2-ig vizsgálja? Hermione <-> Hermionét

## Ötletek

- [ ] Nehézség emelkedjen játék közben
- [x] Hang a helyes/helytelen válaszhoz
- [ ] Heti statisztika a gyereknek
