import random


def rzut_kostka(sciany, ile=1):
    # losuje rzut kostkami, np. 1k20 albo 1k6
    suma = 0
    for i in range(ile):
        suma += random.randint(1, sciany)
    return suma


class Istota:
    def __init__(self, nazwa, symbol="@", maks_zycie=20, atak=4, obrona=2, zrecznosc=3, poziom=1):
        self.nazwa = nazwa
        self.symbol = symbol[0]
        self.maks_zycie = maks_zycie
        self.zycie = maks_zycie
        self.atak = atak
        self.obrona = obrona
        self.zrecznosc = zrecznosc
        self.poziom = poziom

    def aktualne_zycie(self):
        return self.zycie

    def czy_zyje(self):
        return self.zycie > 0

    def otrzymaj_obrazenia(self, ile):
        # odejmuje życie, ale nie schodzi poniżej zera
        if ile <= 0:
            return 0
        przed = self.zycie
        self.zycie -= ile
        if self.zycie < 0:
            self.zycie = 0
        return przed - self.zycie

    def ulecz(self, ile):
        # leczy żywą istotę maksymalnie do pełnego życia
        if not self.czy_zyje() or ile <= 0:
            return 0
        przed = self.zycie
        self.zycie += ile
        if self.zycie > self.maks_zycie:
            self.zycie = self.maks_zycie
        return self.zycie - przed

    def atakuj(self, cel):
        # jeden atak na inną istotę
        if not self.czy_zyje():
            return {
                "trafiono": False,
                "krytyk": False,
                "rzut_trafienia": 0,
                "rzut_obrazen": 0,
                "obrazenia": 0,
                "opis": f"{self.nazwa} nie żyje i nie może atakować."
            }

        if not cel.czy_zyje():
            return {
                "trafiono": False,
                "krytyk": False,
                "rzut_trafienia": 0,
                "rzut_obrazen": 0,
                "obrazenia": 0,
                "opis": f"{cel.nazwa} już nie żyje."
            }

        rzut_trafienia = rzut_kostka(20)
        krytyk = False

        # 1 to zawsze pudło, a 20 to zawsze krytyk
        if rzut_trafienia == 1:
            trafiono = False
        elif rzut_trafienia == 20:
            trafiono = True
            krytyk = True
        else:
            trafiono = (rzut_trafienia + self.zrecznosc) >= (10 + cel.zrecznosc)

        if not trafiono:
            return {
                "trafiono": False,
                "krytyk": False,
                "rzut_trafienia": rzut_trafienia,
                "rzut_obrazen": 0,
                "obrazenia": 0,
                "opis": f"{self.nazwa} pudłuje w {cel.nazwa} (1k20: {rzut_trafienia})"
            }

        rzut_obrazen = rzut_kostka(6)
        obrazenia = self.atak + rzut_obrazen - cel.obrona
        # minimalnie 1 obrażenie jak już trafi
        if obrazenia < 1:
            obrazenia = 1

        if krytyk:
            obrazenia = obrazenia * 2

        cel.otrzymaj_obrazenia(obrazenia)

        if krytyk:
            opis = (
                f"{self.nazwa} trafia KRYTYCZNIE {cel.nazwa} za {obrazenia} obr. "
                f"(1k20: {rzut_trafienia}, 1k6: {rzut_obrazen}) -> "
                f"{cel.nazwa} ma {cel.zycie}/{cel.maks_zycie} HP"
            )
        else:
            opis = (
                f"{self.nazwa} trafia {cel.nazwa} za {obrazenia} obr. "
                f"(1k20: {rzut_trafienia}, 1k6: {rzut_obrazen}) -> "
                f"{cel.nazwa} ma {cel.zycie}/{cel.maks_zycie} HP"
            )

        return {
            "trafiono": True,
            "krytyk": krytyk,
            "rzut_trafienia": rzut_trafienia,
            "rzut_obrazen": rzut_obrazen,
            "obrazenia": obrazenia,
            "opis": opis
        }

    def status(self):
        return (
            f"{self.nazwa} ({self.symbol}) - "
            f"HP: {self.zycie}/{self.maks_zycie}, "
            f"Atak: {self.atak}, Obrona: {self.obrona}, Zręczność: {self.zrecznosc}"
        )


class Przedmiot:
    def __init__(self, nazwa, symbol="*"):
        self.nazwa = nazwa
        self.symbol = symbol[0]


def wczytaj_potwory(nazwa_pliku="potwory.txt"):
    # wczytuje potwory z pliku tekstowego
    potwory = []
    with open(nazwa_pliku, "r", encoding="utf-8") as f:
        for linia in f:
            linia = linia.strip()
            if not linia or linia.startswith("#"):
                continue
            czesci = linia.split(";")
            poziom = int(czesci[0])
            nazwa = czesci[1]
            symbol = czesci[2]
            maks_zycie = int(czesci[3])
            atak = int(czesci[4])
            obrona = int(czesci[5])
            zrecznosc = int(czesci[6])
            potwor = Istota(nazwa, symbol, maks_zycie, atak, obrona, zrecznosc, poziom)
            potwory.append(potwor)
    return potwory


class Mapa:
    def __init__(self, szerokosc, wysokosc, znak="."):
        self.szerokosc = szerokosc
        self.wysokosc = wysokosc
        self.pola = [[znak] * szerokosc for _ in range(wysokosc)]
        self.istoty = {}      # (x, y): Istota
        self.przedmioty = {}  # (x, y): [Przedmiot, itd.]

    @classmethod
    def wczytaj_z_pliku(cls, nazwa_pliku):
        with open(nazwa_pliku, "r", encoding="utf-8") as f:
            linie = [linia.strip() for linia in f if linia.strip()]
        mapa = cls(len(linie[0]), len(linie))
        mapa.pola = [list(linia) for linia in linie]
        return mapa

    def w_granicach(self, x, y):
        return 0 <= x < self.szerokosc and 0 <= y < self.wysokosc

    def zmien_pole(self, x, y, znak):
        if not self.w_granicach(x, y):
            return False
        if znak == "#" and ((x, y) in self.istoty or (x, y) in self.przedmioty):
            return False
        self.pola[y][x] = znak
        return True

    def czy_mozna_przedmiot(self, x, y):
        return self.w_granicach(x, y) and self.pola[y][x] != "#"

    def czy_mozna_istote(self, x, y):
        return (
            self.w_granicach(x, y)
            and self.pola[y][x] != "#"
            and (x, y) not in self.istoty
        )

    def umiesc_przedmiot(self, przedmiot, x, y):
        if not self.czy_mozna_przedmiot(x, y):
            return False
        self.przedmioty.setdefault((x, y), []).append(przedmiot)
        return True

    def umiesc_istote(self, istota, x, y):
        if not self.czy_mozna_istote(x, y):
            return False
        self.istoty[(x, y)] = istota
        return True

    def usun_przedmiot(self, x, y):
        lista = self.przedmioty.get((x, y))
        if not lista:
            return None
        przedmiot = lista.pop()
        if not lista:
            del self.przedmioty[(x, y)]
        return przedmiot

    def usun_istote(self, x, y):
        return self.istoty.pop((x, y), None)

    def przesun_istote(self, x1, y1, x2, y2):
        if (x1, y1) not in self.istoty or not self.czy_mozna_istote(x2, y2):
            return False
        self.istoty[(x2, y2)] = self.istoty.pop((x1, y1))
        return True

    def przesun_przedmiot(self, x1, y1, x2, y2):
        if (x1, y1) not in self.przedmioty or not self.czy_mozna_przedmiot(x2, y2):
            return False
        przedmiot = self.usun_przedmiot(x1, y1)
        self.umiesc_przedmiot(przedmiot, x2, y2)
        return True

    def raport(self):
        linie = ["Istoty:"]
        for (x, y), istota in self.istoty.items():
            linie.append(f"  {istota.nazwa} ({istota.symbol}) na ({x}, {y})")
        linie.append("Przedmioty:")
        for (x, y), lista in self.przedmioty.items():
            for p in lista:
                linie.append(f"  {p.nazwa} ({p.symbol}) na ({x}, {y})")
        return "\n".join(linie)

    def wyswietl(self):
        for y in range(self.wysokosc):
            wiersz = ""
            for x in range(self.szerokosc):
                if (x, y) in self.istoty:
                    wiersz += self.istoty[(x, y)].symbol
                elif (x, y) in self.przedmioty:
                    wiersz += self.przedmioty[(x, y)][-1].symbol
                else:
                    wiersz += self.pola[y][x]
            print(wiersz)


# Prosty interfejs tekstowy
if __name__ == "__main__":
    wybor = input("1 - z pliku (plansza.txt), 2 - pusta mapa: ")
    if wybor == "1":
        mapa = Mapa.wczytaj_z_pliku("plansza.txt")
    else:
        mapa = Mapa(6, 5, ".")

    while True:
        print()
        mapa.wyswietl()
        print("1:Dodaj istotę 2:Usuń istotę 3:Przesuń istotę")
        print("4:Dodaj przedmiot 5:Usuń przedmiot 6:Przesuń przedmiot")
        print("7:Zmień pole 8:Raport 0:Koniec")
        cmd = input("> ")

        if cmd == "0":
            break
        elif cmd == "1":
            n = input("Nazwa: ")
            x, y = map(int, input("x y: ").split())
            print("OK" if mapa.umiesc_istote(Istota(n), x, y) else "Błąd")
        elif cmd == "2":
            x, y = map(int, input("x y: ").split())
            print("Usunięto" if mapa.usun_istote(x, y) else "Brak")
        elif cmd == "3":
            x1, y1 = map(int, input("Skąd x y: ").split())
            x2, y2 = map(int, input("Dokąd x y: ").split())
            print("OK" if mapa.przesun_istote(x1, y1, x2, y2) else "Błąd")
        elif cmd == "4":
            n = input("Nazwa: ")
            x, y = map(int, input("x y: ").split())
            print("OK" if mapa.umiesc_przedmiot(Przedmiot(n), x, y) else "Błąd")
        elif cmd == "5":
            x, y = map(int, input("x y: ").split())
            print("Usunięto" if mapa.usun_przedmiot(x, y) else "Brak")
        elif cmd == "6":
            x1, y1 = map(int, input("Skąd x y: ").split())
            x2, y2 = map(int, input("Dokąd x y: ").split())
            print("OK" if mapa.przesun_przedmiot(x1, y1, x2, y2) else "Błąd")
        elif cmd == "7":
            x, y = map(int, input("x y: ").split())
            z = input("Znak (. lub #): ")
            print("OK" if mapa.zmien_pole(x, y, z) else "Błąd")
        elif cmd == "8":
            print(mapa.raport())
