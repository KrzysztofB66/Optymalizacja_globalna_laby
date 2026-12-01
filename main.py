import math
import random
from operator import itemgetter

from requests_toolbelt.utils.deprecated import find_xml


def funkcja_rastrigina(x, A, omega):
    suma = 0
    for x_i in x:
        suma += x_i**2 - A * math.cos(omega * x_i)
    return A * len(x) + suma

def dlugosc_wektora_binarnego(a, b, d):
    liczba_wartosci = int((b - a) * (10**d) + 1)
    m = 1
    while not (2**(m - 1) <= liczba_wartosci <= 2**m):
        m += 1
    return m

def podaj_dlugosci_binarne(przedzialy):
    dlugosci_binarne = []
    for a, b, d in przedzialy:
        dlugosci_binarne.append(dlugosc_wektora_binarnego(a, b, d))
    print("Długości kodu binarnego")
    print(dlugosci_binarne)

    return dlugosci_binarne

def dekodowanie_chromosomu(chromosom, przedzialy, dlugosci_binarne):
    wartosci = []
    for i in range(len(przedzialy)):
        a, b, d = przedzialy[i]
        m = dlugosci_binarne[i]
        postac_dzisietna_genu = int(chromosom[i], 2)
        x =  a + (b - a) * postac_dzisietna_genu / (2**m - 1) # pytanie do skalowania? !!!!! 21 - 1
        wartosci.append(x)
    return wartosci

def generuj_populacje(rozmiar_populacji, dlugosci_binarne):
    populacja = []
    for i in range(rozmiar_populacji):
        chromosom = []
        # for j in range(len(dlugosci_binarne)):
        #     m = dlugosci_binarne[j]
        #     gen = ""
        #     for k in range(m):
        #         gen += str(random.randint(0, 1))
        #     chromosom.append(gen)

        # Dla minimalnej liczby podziału przedziału
        for j in range(len(dlugosci_binarne)):
            a, b, d = przedzialy[j]
            m = dlugosci_binarne[j]
            liczba_wartosci = int((b - a) * (10 ** d) + 1)
            wartosc_dziesietna = random.randint(0, liczba_wartosci - 1)
            gen = format(wartosc_dziesietna, f'0{m}b')
            chromosom.append(gen)

        populacja.append(chromosom)
    return populacja

def kodowanie(A, omega, przedzialy, dlugosci_binarne, populacja):
    print("Dekodowanie i ocena osobników")
    x_wyniki = []
    f_x_wyniki = []
    for osobnik in populacja:
        x = dekodowanie_chromosomu(osobnik, przedzialy, dlugosci_binarne)
        f_x = funkcja_rastrigina(x, A, omega)
        print(f"{osobnik}: x = {x}, F(x) = {f_x:.4f}")
        x_wyniki.append(x)
        f_x_wyniki.append(f_x)

    return x_wyniki, f_x_wyniki

# Metody selekcji
def selekcja_turniejowa(populacja, oceny, il, j=2, tryb="min"):
    nowa_populacja = []
    i = 0
    while i < il:
        indeksy = random.sample(range(il), j) # bez zwracania
        grupa = []
        k = 0
        while k < j:
            grupa.append((populacja[indeksy[k]], oceny[indeksy[k]]))
            k += 1

        # wybór najlepszego osobnika
        zwyciezca = grupa[0]
        t = 1
        while t < len(grupa):
            if tryb == "min":
                if grupa[t][1] < zwyciezca[1]:
                    zwyciezca = grupa[t]
            else:
                if grupa[t][1] > zwyciezca[1]:
                    zwyciezca = grupa[t]
            t += 1

        nowa_populacja.append(zwyciezca[0])
        i += 1

    print("Nowa populacja (turniejowa):")
    i = 0
    while i < len(nowa_populacja):
        print(nowa_populacja[i])
        i += 1
    return nowa_populacja


def selekcja_rankingowa(populacja, oceny, il, tryb="min"):
    # łączenie populacji z ocenami
    dane = []
    i = 0
    while i < len(populacja):
        dane.append((populacja[i], oceny[i]))
        i += 1

    # sortowanie (bąbelkowe)
    n = len(dane)
    i = 0
    while i < n - 1:
        j = 0
        while j < n - i - 1:
            if tryb == "min":
                if dane[j][1] > dane[j + 1][1]:
                    dane[j], dane[j + 1] = dane[j + 1], dane[j]
            else:
                if dane[j][1] < dane[j + 1][1]:
                    dane[j], dane[j + 1] = dane[j + 1], dane[j]
            j += 1
        i += 1

    nowa_populacja = []
    i = 0
    while i < il:
        r1 = random.randint(0, il - 1) # im wieksze r1 tym wieksza szansa do wybrania osobnika
        r2 = random.randint(0, r1)
        wybrany = dane[r2][0]
        nowa_populacja.append(wybrany)
        i += 1

    print("Nowa populacja (rankingowa):")
    i = 0
    while i < len(nowa_populacja):
        print(nowa_populacja[i])
        i += 1
    return nowa_populacja


def selekcja_ruletki(populacja, oceny, il, tryb="min"):
    # przekształcenie ocen (dla minimum odwracamy)
    # oceny - wartości przystosowania
    if tryb == "min":
        max_f = oceny[0]
        i = 1
        while i < len(oceny):
            if oceny[i] > max_f:
                max_f = oceny[i]
            i += 1

        oceny_przekszt = []
        i = 0
        while i < len(oceny):
            oceny_przekszt.append(max_f - oceny[i])
            i += 1
    else:
        oceny_przekszt = oceny[:]

    # suma wszystkich ocen
    F = 0
    i = 0
    while i < len(oceny_przekszt):
        F += oceny_przekszt[i]
        i += 1

    # obliczenie p_i
    p = []
    i = 0
    while i < len(oceny_przekszt):
        p.append(oceny_przekszt[i] / F)
        i += 1

    # obliczenie q_i (dystrybuanty)
    q = []
    suma = 0
    i = 0
    while i < len(p):
        suma += p[i]
        q.append(suma)
        i += 1

    print("Prawdopodobieństwa p_i:")
    for pi in p:
        print(pi, end=" ")

    print()

    print("Dystrybuanta q_i:")
    for qi in q:
        print(qi, end=" ")

    print()

    nowa_populacja = []
    i = 0
    while i < il:
        r = random.random()
        j = 0
        while j < len(q):
            if r <= q[j]:
                nowa_populacja.append(populacja[j])
                break
            j += 1
        i += 1

    print("Nowa populacja (ruletka):")
    i = 0
    while i < len(nowa_populacja):
        print(nowa_populacja[i])
        i += 1
    return nowa_populacja

def mutacja(populacja, p_m):
    nowa_populacja = []
    for chromosom in populacja:
        nowy_chromosom = []
        for gen in chromosom:
            gen_po_mutacji = ""
            for bit in gen:
                r = random.random()
                if r < p_m:
                    if bit == '0':
                        bit = '1'
                    else:
                        bit = '0'
                gen_po_mutacji += bit
            nowy_chromosom.append(gen_po_mutacji)
        nowa_populacja.append(nowy_chromosom)

    print("\nNowa populacja po mutacji:")
    for osobnik in nowa_populacja:
        print(osobnik)
    return nowa_populacja


def inwersja(populacja, p_i):
    nowa_populacja = []
    for chromosom in populacja:
        r = random.random()
        if r < p_i:
            laczny = "".join(chromosom)
            m = len(laczny)

            p1, p2 = sorted(random.sample(range(m), 2)) # wybieranie punktów do inwersji

            # Odwracanie fragmentu
            odwrocony_fragment = ""
            for i in range(p2, p1 - 1, -1):
                odwrocony_fragment += laczny[i]

            laczny = laczny[:p1] + odwrocony_fragment + laczny[p2 + 1:]

            nowy_chromosom = []
            start = 0
            for gen in chromosom:
                end = start + len(gen)
                nowy_chromosom.append(laczny[start:end])
                start = end

            nowa_populacja.append(nowy_chromosom)
        else:
            nowa_populacja.append(chromosom)

    print("\nNowa populacja po inwersji:")
    for osobnik in nowa_populacja:
        print(osobnik)
    return nowa_populacja

# Krzyżowanie

def wybierz_do_krzyzowania(populacja, p_k,):
    wybrane = []
    for ch in populacja:
        r = random.random()
        if r < p_k:
            wybrane.append(ch)

    if len(wybrane) % 2 != 0:
        wybrane.pop(random.randint(0, len(wybrane) - 1))
    random.shuffle(wybrane)

    print(f"\nWybrane do krzyżowania:")
    if wybrane:
        for osobnik in wybrane:
            print(osobnik)
    else:
        print("Brak wybranych osobników do krzyżowania.")

    return wybrane


def podziel_na_geny(laczny, wzorzec):
    nowy = []
    start = 0
    for gen in wzorzec:
        koniec = start + len(gen)
        nowy.append(laczny[start:koniec])
        start = koniec
    return nowy


def krzyzowanie_jednopunktowe(populacja, p_k):
    wybrane = wybierz_do_krzyzowania(populacja, p_k)
    nowa_populacja = []

    for i in range(0, len(wybrane), 2):
        rodzic1 = "".join(wybrane[i])
        rodzic2 = "".join(wybrane[i + 1])
        m = len(rodzic1)
        punkt = random.randint(1, m - 1)

        potomek1 = rodzic1[:punkt] + rodzic2[punkt:]
        potomek2 = rodzic2[:punkt] + rodzic1[punkt:]

        nowa_populacja.extend([
            podziel_na_geny(potomek1, wybrane[i]),
            podziel_na_geny(potomek2, wybrane[i + 1])
        ])

    print("\nNowa populacja po krzyżowaniu jednopunktowym:")
    for osobnik in nowa_populacja:
        print(osobnik)
    return nowa_populacja


def krzyzowanie_dwupunktowe(populacja, p_k):
    wybrane = wybierz_do_krzyzowania(populacja, p_k)
    nowa_populacja = []

    for i in range(0, len(wybrane), 2):
        rodzic1 = "".join(wybrane[i])
        rodzic2 = "".join(wybrane[i + 1])
        m = len(rodzic1)
        p1, p2 = sorted(random.sample(range(1, m), 2))

        potomek1 = rodzic1[:p1] + rodzic2[p1:p2] + rodzic1[p2:]
        potomek2 = rodzic2[:p1] + rodzic1[p1:p2] + rodzic2[p2:]

        nowa_populacja.extend([
            podziel_na_geny(potomek1, wybrane[i]),
            podziel_na_geny(potomek2, wybrane[i + 1])
        ])

    print("\nNowa populacja po krzyżowaniu dwupunktowym:")
    for osobnik in nowa_populacja:
        print(osobnik)
    return nowa_populacja


def krzyzowanie_wielopunktowe(populacja, p_k):
    wybrane = wybierz_do_krzyzowania(populacja, p_k)
    nowa_populacja = []

    for i in range(0, len(wybrane), 2):
        rodzic1 = "".join(wybrane[i])
        rodzic2 = "".join(wybrane[i + 1])
        m = len(rodzic1)
        liczba_punktow = random.randint(2, min(6, m // 2))
        punkty = sorted(random.sample(range(1, m), liczba_punktow))

        potomek1, potomek2 = "", ""
        zmiana = 0
        poprzedni = 0
        for p in punkty + [m]:
            if zmiana == 0:
                potomek1 += rodzic1[poprzedni:p]
                potomek2 += rodzic2[poprzedni:p]
            else:
                potomek1 += rodzic2[poprzedni:p]
                potomek2 += rodzic1[poprzedni:p]
            zmiana = 1 - zmiana
            poprzedni = p

        nowa_populacja.extend([
            podziel_na_geny(potomek1, wybrane[i]),
            podziel_na_geny(potomek2, wybrane[i + 1])
        ])

    print("\nNowa populacja po krzyżowaniu wielopunktowym:")
    for osobnik in nowa_populacja:
        print(osobnik)
    return nowa_populacja


def krzyzowanie_rownomierne(populacja, p_k):
    wybrane = wybierz_do_krzyzowania(populacja, p_k)
    nowa_populacja = []

    for i in range(0, len(wybrane), 2):
        rodzic1 = "".join(wybrane[i])
        rodzic2 = "".join(wybrane[i + 1])
        m = len(rodzic1)
        wzorzec = ""
        for _ in range(m):
            wzorzec += str(random.randint(0, 1))

        potomek1, potomek2 = "", ""
        for j in range(m):
            if wzorzec[j] == '0':
                potomek1 += rodzic1[j]
                potomek2 += rodzic2[j]
            else:
                potomek1 += rodzic2[j]
                potomek2 += rodzic1[j]

        nowa_populacja.extend([
            podziel_na_geny(potomek1, wybrane[i]),
            podziel_na_geny(potomek2, wybrane[i + 1])
        ])

    print("\nNowa populacja po krzyżowaniu równomiernym:")
    for osobnik in nowa_populacja:
        print(osobnik)
    return nowa_populacja

def podziel_na_geny(laczny, wzorzec):
    nowy = []
    start = 0
    for gen in wzorzec:
        koniec = start + len(gen)
        nowy.append(laczny[start:koniec])
        start = koniec
    return nowy

# Sukcesja

def sukcesja_trywialna(nowa_populacja, il):
    print("\nSukcesja trywialna:")
    wynik = nowa_populacja[:il]
    for osobnik in wynik:
        print(osobnik)
    return wynik


def sukcesja_losowa(stara_populacja, nowa_populacja, il):
    print("\nSukcesja losowa:")
    polaczona = stara_populacja + nowa_populacja
    random.shuffle(polaczona)
    wynik = polaczona[:il]
    for osobnik in wynik:
        print(osobnik)
    return wynik


def sukcesja_elitarna(stara_populacja, oceny_stare, nowa_populacja, oceny_nowe, il, tryb="min"):
    print(f"\nSukcesja elitarna (tryb={tryb}):")
    polaczona = stara_populacja + nowa_populacja
    oceny_polaczone = oceny_stare + oceny_nowe
    dane = list(zip(polaczona, oceny_polaczone)) # łączenie osobników z ocenami aby wybrać n najlepszych

    if tryb == "min":
        dane = sorted(dane, key=itemgetter(1))
    else:
        dane= sorted(dane, key=itemgetter(1), reverse=True)

    wynik = []
    for osobnik, _ in dane[:il]:
        wynik.append(osobnik)
        print(osobnik)

    return wynik


def algorytm_genetyczny( A, omega, przedzialy, dlugosci_binarne, rozmiar_populacji=10, liczba_epok=10, tryb="min",
    p_m=0.1, p_i=0.1, p_k=0.7, sukcesja_typ="elitarna"):

    populacja = generuj_populacje(rozmiar_populacji, dlugosci_binarne)
    print(f"Populacja początkowa:")
    for osobnik in populacja:
        print(osobnik)
    x, f_x = kodowanie(A, omega, przedzialy, dlugosci_binarne, populacja)

    for epoka in range(1, liczba_epok + 1):
        #Selekcja
        rodzice = selekcja_ruletki(populacja, f_x, rozmiar_populacji, tryb=tryb)
        # Krzyżowanie
        potomkowie = krzyzowanie_rownomierne(rodzice, p_k)
        # Mutacja
        potomkowie = mutacja(potomkowie, p_m)
        # Inwersja
        potomkowie = inwersja(potomkowie, p_i)
        # Ocena
        x, f_x_potomkow = kodowanie(A, omega, przedzialy, dlugosci_binarne, potomkowie)
        # Sukcesja
        if sukcesja_typ == "trywialna":
            populacja = sukcesja_trywialna(potomkowie, rozmiar_populacji)
            x, f_x = kodowanie(A, omega, przedzialy, dlugosci_binarne, populacja)
        elif sukcesja_typ == "losowa":
            populacja = sukcesja_losowa(populacja, potomkowie, rozmiar_populacji)
            x, f_x = kodowanie(A, omega, przedzialy, dlugosci_binarne, populacja)
        elif sukcesja_typ == "elitarna":
            populacja = sukcesja_elitarna(populacja, f_x, potomkowie, f_x_potomkow, rozmiar_populacji, tryb)
            x, f_x = kodowanie(A, omega, przedzialy, dlugosci_binarne, populacja)

        if tryb == "min":
            najlepszy = min(f_x)
        else:
            najlepszy = max(f_x)
        print(f"\nNajlepszy wynik w epoce {epoka}: {najlepszy}")

    return populacja, f_x
if __name__ == "__main__":
    A = 10
    omega = 20 * math.pi
    # (a, b, d)
    przedzialy = [(-1, 1, 1), (-1, 1, 1), (-1, 1, 2)]
    rozmiar_populacji = 10

    dlugosci_binarne = podaj_dlugosci_binarne(przedzialy)
    populacja = generuj_populacje(rozmiar_populacji, dlugosci_binarne)
    #
    # x, oceny = kodowanie(A, omega, przedzialy, dlugosci_binarne, populacja)

    # selekcja_turniejowa(populacja, oceny, 5, j=2, tryb="max")
    # selekcja_rankingowa(populacja, oceny, 5, tryb="max")
    # selekcja_ruletki(populacja, oceny, 5, tryb="max")
    # selekcja_turniejowa(populacja, oceny, 5, j=2, tryb="min")
    # selekcja_rankingowa(populacja, oceny, 5, tryb="min")
    # selekcja_ruletki(populacja, oceny, 5, tryb="min")
    #
    # print("Populacja orginalna:")
    # for _ in range(len(populacja)):
    #     print(populacja[_])
    # # Mutacja
    # p_m = 0.1
    #
    # mutacja(populacja, p_m)
    # # Inwersja
    # print("Populacja orginalna:")
    # for _ in range(len(populacja)):
    #     print(populacja[_])
    # p_i = 0.1
    #
    # inwersja(populacja, p_i)

    # print("Krzyżowanie")
    # p_k = 0.7
    # krzyzowanie_jednopunktowe(populacja, p_k)
    # krzyzowanie_dwupunktowe(populacja, p_k)
    # krzyzowanie_wielopunktowe(populacja, p_k)
    # krzyzowanie_rownomierne(populacja, p_k)

    algorytm_genetyczny(A, omega, przedzialy, dlugosci_binarne, rozmiar_populacji=rozmiar_populacji, liczba_epok=10,
                        tryb="min",p_m=0.1, p_i=0.1, p_k=0.7, sukcesja_typ="trywialna") #trywialna, losowa, elitarna
