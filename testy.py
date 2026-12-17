from mapa import Mapa, Istota, Przedmiot, wczytaj_potwory

# 1. Pusta mapa i zmiana pola
m = Mapa(4, 4, "#")
assert not m.czy_mozna_istote(1, 1)
assert m.zmien_pole(1, 1, ".")
assert m.czy_mozna_istote(1, 1)

# 2. Wczytywanie z pliku
m2 = Mapa.wczytaj_z_pliku("plansza.txt")
assert m2.szerokosc == 6 and m2.wysokosc == 5
assert not m2.czy_mozna_istote(0, 0)  # ściana
assert m2.czy_mozna_istote(1, 1)      # podłoga

# 3. Istoty: dodawanie, przesuwanie, usuwanie
gracz = Istota("Gracz", "@")
assert m2.umiesc_istote(gracz, 1, 1)
assert not m2.umiesc_istote(Istota("Orc", "O"), 1, 1)  # zajęte
assert m2.przesun_istote(1, 1, 2, 1)
assert m2.usun_istote(2, 1) == gracz

# 4. Przedmioty: wiele na jednym polu, przesuwanie, usuwanie
miecz = Przedmiot("Miecz", "/")
klucz = Przedmiot("Klucz", "k")
assert m2.umiesc_przedmiot(miecz, 1, 1)
assert m2.umiesc_przedmiot(klucz, 1, 1)
assert m2.przesun_przedmiot(1, 1, 1, 2)
assert m2.usun_przedmiot(1, 2) == klucz
assert m2.usun_przedmiot(1, 1) == miecz

# 5. Raport tekstowy
m2.umiesc_istote(gracz, 1, 1)
m2.umiesc_przedmiot(miecz, 2, 2)
tekst = m2.raport()
assert "Gracz (@) na (1, 1)" in tekst
assert "Miecz (/) na (2, 2)" in tekst

print("Testy mapy przeszły poprawnie!")
print("\nPrzykładowy raport mapy:\n" + tekst)


# 6. Leczenie, ranienie, sprawdzanie życia i czy istota żyje
print("\n=== Testy życia, ranienia i leczenia ===")
ksiaze = Istota("Książę", "@", maks_zycie=20, atak=4, obrona=2, zrecznosc=5)
print("Start:", ksiaze.status())
assert ksiaze.aktualne_zycie() == 20
assert ksiaze.czy_zyje()

# ranienie istoty
zadane = ksiaze.otrzymaj_obrazenia(7)
assert zadane == 7
assert ksiaze.aktualne_zycie() == 13
assert ksiaze.czy_zyje()
print(f"Po otrzymaniu 7 obr.: {ksiaze.aktualne_zycie()}/{ksiaze.maks_zycie} HP, żyje: {ksiaze.czy_zyje()}")

# ujemne albo zerowe obrażenia nic nie robią
assert ksiaze.otrzymaj_obrazenia(0) == 0
assert ksiaze.otrzymaj_obrazenia(-5) == 0
assert ksiaze.aktualne_zycie() == 13

# leczenie istoty
uleczone = ksiaze.ulecz(4)
assert uleczone == 4
assert ksiaze.aktualne_zycie() == 17
print(f"Po uleczeniu o 4: {ksiaze.aktualne_zycie()}/{ksiaze.maks_zycie} HP")

# leczenie nie może przekroczyć maks_zycie
uleczone = ksiaze.ulecz(50)
assert uleczone == 3
assert ksiaze.aktualne_zycie() == 20
print(f"Po próbie uleczenia o 50: {ksiaze.aktualne_zycie()}/{ksiaze.maks_zycie} HP")

# śmiertelne obrażenia nie schodzą poniżej zera
zadane = ksiaze.otrzymaj_obrazenia(100)
assert zadane == 20
assert ksiaze.aktualne_zycie() == 0
assert not ksiaze.czy_zyje()
print(f"Po otrzymaniu 100 obr.: {ksiaze.aktualne_zycie()}/{ksiaze.maks_zycie} HP, żyje: {ksiaze.czy_zyje()}")

# martwej istoty nie da się uleczyć
assert ksiaze.ulecz(10) == 0
assert ksiaze.aktualne_zycie() == 0
assert not ksiaze.czy_zyje()


# 7. Pojedynczy atak między istotami
print("\n=== Testy pojedynczych ataków ===")
atakujacy = Istota("Książę", "@", maks_zycie=20, atak=5, obrona=2, zrecznosc=5)
cel = Istota("Pomniejszy demon", "d", maks_zycie=20, atak=3, obrona=1, zrecznosc=4)

for i in range(5):
    cel.zycie = cel.maks_zycie
    wynik = atakujacy.atakuj(cel)
    assert 1 <= wynik["rzut_trafienia"] <= 20
    if wynik["trafiono"]:
        assert 1 <= wynik["rzut_obrazen"] <= 6
        assert wynik["obrazenia"] >= 1
        assert cel.aktualne_zycie() == cel.maks_zycie - wynik["obrazenia"]
    else:
        assert wynik["obrazenia"] == 0
        assert cel.aktualne_zycie() == cel.maks_zycie
    print(f"  Atak {i + 1}: {wynik['opis']}")

# atak martwej istoty albo na martwą istotę nie zadaje obrażeń
martwy = Istota("Pokonany demon", "d", maks_zycie=10)
martwy.otrzymaj_obrazenia(10)
wynik_martwy1 = martwy.atakuj(atakujacy)
wynik_martwy2 = atakujacy.atakuj(martwy)
assert not wynik_martwy1["trafiono"] and wynik_martwy1["obrazenia"] == 0
assert not wynik_martwy2["trafiono"] and wynik_martwy2["obrazenia"] == 0


# funkcje pomocnicze do testowania całych walk bez mapy
def skopiuj_istote(wzor):
    return Istota(
        wzor.nazwa,
        wzor.symbol,
        wzor.maks_zycie,
        wzor.atak,
        wzor.obrona,
        wzor.zrecznosc
    )


def przeprowadz_walke(istota1, istota2, pokaz_raport=False):
    # dwie istoty biją się na zmianę aż jedna zginie
    tury = 0
    ataki1 = 0
    trafienia1 = 0
    krytyki1 = 0
    ataki2 = 0
    trafienia2 = 0
    krytyki2 = 0

    if pokaz_raport:
        print("\n----------------------------------------")
        print("WALKA:")
        print("  1)", istota1.status())
        print("  2)", istota2.status())
        print("----------------------------------------")

    while istota1.czy_zyje() and istota2.czy_zyje() and tury < 200:
        tury += 1
        if pokaz_raport:
            print(f"Tura {tury}:")

        w1 = istota1.atakuj(istota2)
        ataki1 += 1
        if w1["trafiono"]:
            trafienia1 += 1
        if w1["krytyk"]:
            krytyki1 += 1
        if pokaz_raport:
            print(" ", w1["opis"])

        if not istota2.czy_zyje():
            break

        w2 = istota2.atakuj(istota1)
        ataki2 += 1
        if w2["trafiono"]:
            trafienia2 += 1
        if w2["krytyk"]:
            krytyki2 += 1
        if pokaz_raport:
            print(" ", w2["opis"])

    if istota1.czy_zyje() and not istota2.czy_zyje():
        zwyciezca = 1
        hp_zwyciezcy = istota1.aktualne_zycie()
        nazwa_zwyciezcy = istota1.nazwa
    elif istota2.czy_zyje() and not istota1.czy_zyje():
        zwyciezca = 2
        hp_zwyciezcy = istota2.aktualne_zycie()
        nazwa_zwyciezcy = istota2.nazwa
    else:
        zwyciezca = 0
        hp_zwyciezcy = 0
        nazwa_zwyciezcy = "Nikt"

    if pokaz_raport:
        print(f"Koniec po {tury} turach! Wygrywa: {nazwa_zwyciezcy} (zostało {hp_zwyciezcy} HP)")

    return {
        "zwyciezca": zwyciezca,
        "tury": tury,
        "hp_zwyciezcy": hp_zwyciezcy,
        "ataki1": ataki1,
        "trafienia1": trafienia1,
        "krytyki1": krytyki1,
        "ataki2": ataki2,
        "trafienia2": trafienia2,
        "krytyki2": krytyki2
    }


def powtorz_walki(wzor1, wzor2, ile_walk=500):
    # powtarzamy walkę wiele razy i zmieniamy kto zaczyna żeby było sprawiedliwie
    wygrane1 = 0
    wygrane2 = 0
    suma_tur = 0
    suma_hp1 = 0
    suma_hp2 = 0
    ataki1 = 0
    trafienia1 = 0
    krytyki1 = 0
    ataki2 = 0
    trafienia2 = 0
    krytyki2 = 0

    for i in range(ile_walk):
        a = skopiuj_istote(wzor1)
        b = skopiuj_istote(wzor2)

        if i % 2 == 0:
            wynik = przeprowadz_walke(a, b, pokaz_raport=False)
            if wynik["zwyciezca"] == 1:
                wygrane1 += 1
                suma_hp1 += wynik["hp_zwyciezcy"]
            elif wynik["zwyciezca"] == 2:
                wygrane2 += 1
                suma_hp2 += wynik["hp_zwyciezcy"]

            ataki1 += wynik["ataki1"]
            trafienia1 += wynik["trafienia1"]
            krytyki1 += wynik["krytyki1"]
            ataki2 += wynik["ataki2"]
            trafienia2 += wynik["trafienia2"]
            krytyki2 += wynik["krytyki2"]
        else:
            # w co drugiej walce zaczyna druga istota
            wynik = przeprowadz_walke(b, a, pokaz_raport=False)
            if wynik["zwyciezca"] == 1:
                wygrane2 += 1
                suma_hp2 += wynik["hp_zwyciezcy"]
            elif wynik["zwyciezca"] == 2:
                wygrane1 += 1
                suma_hp1 += wynik["hp_zwyciezcy"]

            ataki1 += wynik["ataki2"]
            trafienia1 += wynik["trafienia2"]
            krytyki1 += wynik["krytyki2"]
            ataki2 += wynik["ataki1"]
            trafienia2 += wynik["trafienia1"]
            krytyki2 += wynik["krytyki1"]

        suma_tur += wynik["tury"]

    procent1 = round(wygrane1 / ile_walk * 100, 1)
    procent2 = round(wygrane2 / ile_walk * 100, 1)
    srednie_tury = round(suma_tur / ile_walk, 1)
    celnosc1 = round(trafienia1 / ataki1 * 100, 1) if ataki1 > 0 else 0
    celnosc2 = round(trafienia2 / ataki2 * 100, 1) if ataki2 > 0 else 0
    sr_hp1 = round(suma_hp1 / wygrane1, 1) if wygrane1 > 0 else 0
    sr_hp2 = round(suma_hp2 / wygrane2, 1) if wygrane2 > 0 else 0

    print(f"\n[{wzor1.nazwa} vs {wzor2.nazwa}] ({ile_walk} walk)")
    print(f"  {wzor1.nazwa}: {wygrane1} wygranych ({procent1}%), celność {celnosc1}%, krytyki {krytyki1}, śr. HP po wygranej: {sr_hp1}")
    print(f"  {wzor2.nazwa}: {wygrane2} wygranych ({procent2}%), celność {celnosc2}%, krytyki {krytyki2}, śr. HP po wygranej: {sr_hp2}")
    print(f"  Średnia długość walki: {srednie_tury} tur")

    return {
        "procent1": procent1,
        "procent2": procent2,
        "celnosc1": celnosc1,
        "celnosc2": celnosc2,
        "srednie_tury": srednie_tury
    }


# wzory postaci z gry
wzor_ksiaze = Istota("Książę", "@", maks_zycie=18, atak=4, obrona=2, zrecznosc=5)
wzor_legat = Istota("Książę (Legat)", "@", maks_zycie=30, atak=8, obrona=4, zrecznosc=6)
wzor_nauczyciel = Istota("Nauczyciel", "T", maks_zycie=25, atak=5, obrona=4, zrecznosc=4)
wzor_maly_demon = Istota("Pomniejszy demon", "d", maks_zycie=14, atak=3, obrona=1, zrecznosc=5)
wzor_demon = Istota("Demon", "D", maks_zycie=28, atak=7, obrona=3, zrecznosc=3)
wzor_ciezki_demon = Istota("Ciężki demon", "G", maks_zycie=30, atak=6, obrona=6, zrecznosc=1)


# 8. Raporty tekstowe z przykładowych walk różnych istot
print("\n=== Raporty tekstowe z przykładowych walk ===")
w = przeprowadz_walke(skopiuj_istote(wzor_ksiaze), skopiuj_istote(wzor_maly_demon), pokaz_raport=True)
assert w["zwyciezca"] in (1, 2) and w["tury"] >= 1

w = przeprowadz_walke(skopiuj_istote(wzor_ksiaze), skopiuj_istote(wzor_demon), pokaz_raport=True)
assert w["zwyciezca"] in (1, 2) and w["tury"] >= 1

w = przeprowadz_walke(skopiuj_istote(wzor_legat), skopiuj_istote(wzor_demon), pokaz_raport=True)
assert w["zwyciezca"] in (1, 2) and w["tury"] >= 1

w = przeprowadz_walke(skopiuj_istote(wzor_nauczyciel), skopiuj_istote(wzor_ciezki_demon), pokaz_raport=True)
assert w["zwyciezca"] in (1, 2) and w["tury"] >= 1


# 9. Wielokrotne powtarzanie walk-sprawdzanie balansu i sensu mechaniki
print("\n=== Podsumowanie wielokrotnych walk (postacie z gry) ===")

# dwie identyczne istoty powinny wygrywać po równo
wzor_a = Istota("Wojownik A", "A", maks_zycie=20, atak=5, obrona=2, zrecznosc=4)
wzor_b = Istota("Wojownik B", "B", maks_zycie=20, atak=5, obrona=2, zrecznosc=4)
wynik_rowne = powtorz_walki(wzor_a, wzor_b, 500)
assert 35 <= wynik_rowne["procent1"] <= 65

wynik_maly = powtorz_walki(wzor_ksiaze, wzor_maly_demon, 500)
assert wynik_maly["procent1"] > 60

wynik_demon = powtorz_walki(wzor_ksiaze, wzor_demon, 500)
assert wynik_demon["procent2"] > 65

wynik_legat = powtorz_walki(wzor_legat, wzor_demon, 500)
assert wynik_legat["procent1"] > 75

powtorz_walki(wzor_nauczyciel, wzor_demon, 500)
powtorz_walki(wzor_nauczyciel, wzor_ciezki_demon, 500)


# sprawdzanie jak każda pojedyncza cecha wpływa na walkę
print("\n=== Wpływ pojedynczych cech (przeciwko bazowej istocie) ===")
bazowy = Istota("Bazowy", "b", maks_zycie=20, atak=5, obrona=2, zrecznosc=4)
wiecej_hp = Istota("Więcej HP (+8)", "H", maks_zycie=28, atak=5, obrona=2, zrecznosc=4)
wiecej_ataku = Istota("Więcej Ataku (+3)", "S", maks_zycie=20, atak=8, obrona=2, zrecznosc=4)
wiecej_obrony = Istota("Więcej Obrony (+3)", "O", maks_zycie=20, atak=5, obrona=5, zrecznosc=4)
wiecej_zrecznosci = Istota("Więcej Zręczności (+3)", "Z", maks_zycie=20, atak=5, obrona=2, zrecznosc=7)

r_hp = powtorz_walki(wiecej_hp, bazowy, 500)
r_atak = powtorz_walki(wiecej_ataku, bazowy, 500)
r_obrona = powtorz_walki(wiecej_obrony, bazowy, 500)
r_zr = powtorz_walki(wiecej_zrecznosci, bazowy, 500)

assert r_hp["procent1"] > 60
assert r_atak["procent1"] > 60
assert r_obrona["procent1"] > 60
assert r_zr["procent1"] > 60
assert r_zr["celnosc1"] > r_zr["celnosc2"]

# 10. Poziomy wyzwań wrogów wczytane z pliku potwory.txt
print("\n=== Poziomy wyzwań potworów (z pliku potwory.txt) ===")
potwory_z_pliku = wczytaj_potwory("potwory.txt")
assert len(potwory_z_pliku) == 5

for p in potwory_z_pliku:
    print(f"  Poziom {p.poziom}: {p.status()}")

p1, p2, p3, p4, p5 = potwory_z_pliku

w_p1 = powtorz_walki(wzor_ksiaze, p1, 500)
w_p2 = powtorz_walki(wzor_ksiaze, p2, 500)
w_p3 = powtorz_walki(wzor_ksiaze, p3, 500)
w_p4 = powtorz_walki(wzor_ksiaze, p4, 500)
w_p5 = powtorz_walki(wzor_ksiaze, p5, 500)

assert w_p1["procent1"] >= 90
assert 65 <= w_p2["procent1"] <= 90
assert 40 <= w_p3["procent1"] <= 60
assert 5 <= w_p4["procent1"] <= 35
assert w_p5["procent1"] == 0


def walka_z_grupa(wzor_bohatera, wzor_wroga, ilu_wrogow):
    # bohater bije pierwszego żywego wroga, a potem biją wszyscy żywi wrogowie
    bohater = skopiuj_istote(wzor_bohatera)
    wrogowie = [skopiuj_istote(wzor_wroga) for _ in range(ilu_wrogow)]
    tury = 0

    while bohater.czy_zyje() and any(w.czy_zyje() for w in wrogowie) and tury < 200:
        tury += 1
        for w in wrogowie:
            if w.czy_zyje():
                bohater.atakuj(w)
                break
        for w in wrogowie:
            if w.czy_zyje() and bohater.czy_zyje():
                w.atakuj(bohater)

    return bohater.czy_zyje()


# test dużej grupy najsłabszych potworów
wygrane_z_grupa = 0
for _ in range(200):
    if walka_z_grupa(wzor_ksiaze, p1, 5):
        wygrane_z_grupa += 1
procent_grupa = round(wygrane_z_grupa / 200 * 100, 1)
print(f"\n[Książę vs grupa 5x {p1.nazwa}] (200 walk): wygrane Księcia {wygrane_z_grupa} ({procent_grupa}%)")
assert procent_grupa < 40

# test najmocniejszego potwora przeciwko rozwiniętemu bohaterowi
wzor_rozwiniety = Istota("Rozwinięty książę", "@", maks_zycie=42, atak=10, obrona=5, zrecznosc=7)
w_boss_rozwiniety = powtorz_walki(wzor_rozwiniety, p5, 500)
assert w_boss_rozwiniety["procent1"] >= 40

print("\nWszystkie testy mapy i systemu walki przeszły poprawnie!")
