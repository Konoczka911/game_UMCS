Autor: Rychard Rashkouski

Gatunek i cechy gry
Robię prostą grę turową typu roguelike w konsoli (grafika ze znaków ASCII). Piszę ją w Pythonie samemu, bez użycia żadnych bibliotek. 

Główne cechy gry:
- Gra jest turowa, a mapa oparta jest o siatkę 2D
- Poziomy (podziemia) generują się losowo
- Jest trwała śmierć (permadeath), jak zginiemy to koniec gry
- Zbieramy przedmioty i walczymy z potworami


Pomysł i krótka fabuła
Pomysł wziąłem z książki. Dawno temu na świecie była wielka wojna z demonami. Teraz demony znowu wracają. 

Gramy młodym księciem, który został otruty i musiał uciekać z kraju razem ze swoim nauczycielem. Przez truciznę postać jest słaba i powoli traci życie. Główna mechanika polega na tym, że bohater ma w sobie "pamięć krwi" dawnego wojownika (Legata). Czasami podczas walki ten przodek na chwilę przejmuje kontrolę nad ciałem bohatera. Wtedy postać robi się dużo silniejsza i nie czuje trucizny, ale trudniej nad nią panować. Nauczyciel chodzi z nami i pomaga w walce. Dokładną fabułę jeszcze wymyślam.


Wygląd i sterowanie
Wszystko wyświetla się w konsoli za pomocą zwykłych znaków, np. @ to nasz gracz, T to nauczyciel, D to demony, a # to ściany.

Sterowanie z klawiatury:
- Postać może chodzić w 8 kierunkach (góra, dół, boki i na skos) za pomocą klawiszy wokół WSAD (albo na strzałkach/numpadzie).
- Atakujemy po prostu wchodząc na potwora.
- Będą też osobne klawisze do prostych akcji: podnoszenie przedmiotów (G), picie mikstur (P), otwieranie ekwipunku (I) i czekanie tury.

System walki
Walka odbywa się w turach (jedna istota atakuje drugą na zmianę). Żeby walki nie były za każdym razem takie same, używam losowania za pomocą kostek (1k20 i 1k6).

Każda istota w grze ma cztery główne cechy do walki:
- Punkty życia (HP) - określa ile istota wytrzyma. Istota żyje dopóki ma więcej niż 0 HP. Może się leczyć (np. miksturą), ale nie ponad swoje maksymalne HP i tylko jak jeszcze żyje.
- Atak - jak mocno bije, dodaje się do obrażeń.
- Obrona - ile obrażeń potrafi zablokować pancerzem.
- Zręczność - decyduje o celności i unikach.

Przebieg pojedynczego ataku:
- Test trafienia: atakujący rzuca kostką 1k20. Trafia, jeśli (1k20 + jego zręczność) jest większe lub równe (10 + zręczność celu).
- Wyjątki przy rzucie 1k20: wyrzucenie 1 to zawsze pudło, a wyrzucenie 20 to zawsze trafienie krytyczne, które zadaje podwójne obrażenia.
- Liczenie obrażeń: po trafieniu atakujący rzuca kostką 1k6 i liczy obrażenia ze wzoru: atak + 1k6 - obrona celu. Minimalne obrażenia po trafieniu to 1 (a przy krytyku wynik mnożymy razy 2).

Dzięki takim cechom różne postacie z gry zachowują się inaczej w walce:
- Książę jest zwinny, ale przez truciznę ma mało HP i słabszy atak, więc z większym demonem sam ma małe szanse.
- Gdy kontrolę przejmuje Legat, wszystkie cechy mocno rosną i wtedy można pokonać nawet silnego demona.
- Nauczyciel ma zrównoważone cechy i dobrą obronę, a ciężkie demony są wolne (niska zręczność), ale bardzo twarde.


Przeciwnicy w grze
Podczas zejścia w dół podziemi gracz trafia na coraz silniejszych wrogów. Wszystkie potwory są podzielone na 5 poziomów wyzwania:

- Poziom 1: Mały chochlik (c) - drobny, słaby stwór (8 HP, Atak 2, Obrona 0, Zręczność 2). Jeden chochlik nie stanowi problemu, ale gdy otoczy nas cała grupa, walka robi się bardzo niebezpieczna.
- Poziom 2: Opętany kultysta (k) - szalony wyznawca demonów (14 HP, Atak 4, Obrona 1, Zręczność 4). Książę zazwyczaj wygrywa taki pojedynek, ale wychodzi z niego mocno poraniony.
- Poziom 3: Pomniejszy demon (d) - typowy potwór z niższych pięter (17 HP, Atak 5, Obrona 2, Zręczność 4). Dla początkującego bohatera to równy przeciwnik (około 50% szans na wygraną).
- Poziom 4: Demon (D) - duży i wytrzymały przeciwnik (28 HP, Atak 7, Obrona 3, Zręczność 3). Bez rozwoju postaci walka z nim jest bardzo ryzykowna i udaje się wygrać tylko przy dużym szczęściu.
- Poziom 5: Arcydemon (A) - najgroźniejszy przeciwnik strzegący portali (45 HP, Atak 10, Obrona 5, Zręczność 6). Na początku gry nie da się go pokonać - trzeba najpierw wzmocnić bohatera i zdobyć lepszy ekwipunek.

Cel gry
Głównym celem gry jest zejście na dół podziemi i powstrzymanie demonów, żeby nie otworzyły portali do świata ludzi.


