# Dokumentacia projektu - Najrychlejsia cesta A -> B

## 1. Kratky opis projektu

Projekt je interaktivna hra/aplikacia v Pythone, ktora hlada najlacnejsiu cestu z bodu A do bodu B cez 2D stvorcekovu mapu. Pouzivatel pred spustenim algoritmu klika do mapy a nastavuje rozne typy terenu.

Pouzite tereny:

- volne policko - cena 0
- les - cena 5
- voda - cena 10
- ohen - cena 20
- stena - cena 999, ale v programe je nastavena ako neprejazdna

Po kliknuti na tlacidlo `Start` sa spusti Dijkstrov algoritmus. Ten vypocita cestu s najmensim suctom cien. Najdena cesta sa potom postupne zobrazi zltou farbou a v polickach sa ukazuje priebezna cena.

Projekt pouziva:

- `tkinter` na graficke okno
- `Canvas` na kreslenie mapy
- triedu `Teren` na ulozenie udajov o terene
- triedu `Hra` ako hlavnu triedu celeho programu
- 2D zoznam na ulozenie mapy
- Dijkstrov algoritmus cez `heapq`

## 2. Importy

```python
import heapq
import tkinter
```

### `heapq`

`heapq` sa pouziva v Dijkstrovom algoritme ako prioritny rad. Vdaka tomu algoritmus vzdy vyberie policko, ku ktoremu sa zatial vieme dostat s najmensou cenou.

### `tkinter`

`tkinter` sa pouziva na vytvorenie okna, tlacidiel, vyberu terenu a kreslenia mapy.

## 3. Trieda `Teren`

```python
class Teren:
    def __init__(self, nazov, cena, farba, prejazdny):
        self.nazov = nazov
        self.cena = cena
        self.farba = farba
        self.prejazdny = prejazdny
```

Kratky popis: Trieda `Teren` reprezentuje jeden typ terenu v mape.

Detailny popis:

Kazdy teren ma svoje vlastnosti:

- `nazov` - nazov terenu, napriklad `Les`
- `cena` - kolko stoji prejst cez tento teren
- `farba` - farba, ktorou sa teren vykresli
- `prejazdny` - ci sa cez teren da prejst

V kode sa z tejto triedy vytvaraju objekty:

```python
self.volne = Teren("Volne", 0, "#f2f2f2", True)
self.les = Teren("Les", 5, "#66bb6a", True)
self.voda = Teren("Voda", 10, "#42a5f5", True)
self.ohen = Teren("Ohen", 20, "#ef5350", True)
self.stena = Teren("Stena", 999, "#424242", False)
```

Stena ma `prejazdny = False`, preto ju Dijkstrov algoritmus preskoci.

## 4. Trieda `Hra`

```python
class Hra:
    def __init__(self):
        ...
```

Kratky popis: Trieda `Hra` obsahuje skoro cely program.

Detailny popis:

Trieda `Hra` je hlavna trieda projektu. Su v nej ulozene vsetky hlavne premenne a funkcie programu. To znamena, ze program uz nepouziva vela globalnych premennych, ale pracuje hlavne cez `self`.

Priklady:

- `self.mapa` - aktualna mapa
- `self.canvas` - kresliaca plocha
- `self.cesta` - najdena cesta
- `self.animacia` - ci sa prave vykresluje cesta
- `self.info` - text s informaciou pre pouzivatela

Vyhoda triedy je v tom, ze vsetko, co patri k hre, je pokope v jednom objekte.

Na konci suboru sa vytvori objekt:

```python
hra = Hra()
hra.spusti()
```

Tym sa vytvori cela aplikacia a spusti sa hlavne okno.

## 5. Metoda `__init__(self)`

Kratky popis: Pripravi celu hru po vytvoreni objektu `Hra`.

Detailny popis:

Metoda `__init__` sa spusti automaticky pri vytvoreni objektu:

```python
hra = Hra()
```

V tejto metode sa nastavia hlavne hodnoty:

- rozmery mapy
- start a ciel
- objekty terenov
- slovnik terenov
- prazdna mapa
- prazdne cisla cesty
- stav animacie
- okno `tkinter`
- vybraty teren
- informacny text
- zoznamy pre stvorce a texty

Na konci zavola:

```python
self.vytvor_okno()
self.nakresli_mriezku()
```

To znamena, ze po vytvoreni objektu `Hra` sa hned vytvori okno a vykresli mapa.

## 6. Hlavne atributy triedy `Hra`

### Rozmery mapy

```python
self.riadky = 20
self.stlpce = 30
self.velkost = 30
```

- `self.riadky` - pocet riadkov mapy
- `self.stlpce` - pocet stlpcov mapy
- `self.velkost` - velkost jedneho policka v pixeloch

### Start a ciel

```python
self.start = [0, 0]
self.ciel = [self.riadky - 1, self.stlpce - 1]
```

- `self.start` je bod A
- `self.ciel` je bod B

### Mapa a cesta

```python
self.mapa = self.prazdna_mapa()
self.cesta = []
self.cisla_cesty = self.prazdne_cisla()
```

- `self.mapa` je 2D zoznam objektov triedy `Teren`
- `self.cesta` obsahuje policka, ktore uz boli zvyraznene zltou farbou
- `self.cisla_cesty` obsahuje priebezne ceny

### Animacia

```python
self.animacia = False
self.cesta_animacie = []
self.miesto_animacie = 0
self.celkova_cena = 0
```

- `self.animacia` blokuje klikanie pocas vykreslovania
- `self.cesta_animacie` obsahuje celu vypocitanu cestu
- `self.miesto_animacie` hovori, ktory krok sa prave kresli
- `self.celkova_cena` je vysledna cena cesty

## 7. Ako je ulozena mapa

Mapa je 2D zoznam. Kazde policko obsahuje objekt triedy `Teren`.

Priklad:

```python
self.mapa[r][s]
```

Ak chceme cenu terenu:

```python
self.mapa[r][s].cena
```

Ak chceme farbu:

```python
self.mapa[r][s].farba
```

Ak chceme vediet, ci sa cez teren da prejst:

```python
self.mapa[r][s].prejazdny
```

## 8. Popis metod triedy `Hra`

### `prazdna_mapa(self)`

Kratky popis: Vytvori prazdnu mapu.

Detailny popis:

Metoda vytvori 2D zoznam s rozmermi mapy. Do kazdeho policka vlozi `self.volne`, teda volny teren s cenou 0.

Pouziva sa:

- pri starte hry
- pri tlacidle `Vymaz mapu`

### `prazdne_cisla(self)`

Kratky popis: Vytvori prazdny 2D zoznam pre priebezne ceny.

Detailny popis:

Metoda vytvori 2D zoznam rovnakej velkosti ako mapa, ale do policok uklada prazdny text `""`. Tento zoznam sa pouziva pri vypisovani cien na najdenej ceste.

### `prazdne_pole(self, hodnota)`

Kratky popis: Vytvori 2D zoznam vyplneny rovnakou hodnotou.

Detailny popis:

Tato metoda je pomocna. Pouziva sa hlavne v Dijkstrovom algoritme, kde treba vytvorit viac pomocnych tabuliek rovnakej velkosti ako mapa.

Napriklad:

```python
ceny = self.prazdne_pole(None)
hotovo = self.prazdne_pole(False)
```

Vyhoda je, ze v metode `najdi_cestu()` uz netreba opakovane pisat dlhe cykly na vytvaranie 2D zoznamov.

### `vytvor_okno(self)`

Kratky popis: Vytvori graficke okno a ovladacie prvky.

Detailny popis:

Tato metoda vytvori vsetko, co je vidiet v okne:

- vrchny panel
- text `Vyber teren:`
- radio buttony na vyber terenu
- tlacidlo `Start`
- tlacidlo `Vymaz mapu`
- informacny text
- canvas na kreslenie mapy

Tiez napoji klikanie mysou:

```python
self.canvas.bind("<Button-1>", self.lavy_klik)
self.canvas.bind("<Button-3>", self.pravy_klik)
```

Lavy klik teda spusta metodu `self.lavy_klik` a pravy klik metodu `self.pravy_klik`.

### `farba(self, teren)`

Kratky popis: Vrati farbu terenu.

Detailny popis:

Metoda dostane objekt triedy `Teren` a vrati jeho atribut `farba`.

```python
return teren.farba
```

### `je_vnutri(self, r, s)`

Kratky popis: Skontroluje, ci su suradnice v mape.

Detailny popis:

Metoda vrati `True`, ak riadok `r` a stlpec `s` patria do mapy. Ak by boli mimo mapy, vrati `False`.

Pouziva sa pri klikani a v Dijkstrovom algoritme.

### `susedia(self, r, s)`

Kratky popis: Vrati platnych susedov policka.

Detailny popis:

Metoda dostane suradnice jedneho policka a pozrie sa na styri smery:

- dole
- hore
- doprava
- dolava

Ak je sused vnutri mapy, prida ho do zoznamu `vysledok`.

V Dijkstrovom algoritme sa potom da jednoducho napisat:

```python
for novy_r, novy_s in self.susedia(r, s):
```

Tym je kod citatelnejsi, lebo kontrola smerov nie je napisana priamo v metode `najdi_cestu()`.

### `je_lepsia_cesta(self, ceny, kroky, r, s, nova_cena, nove_kroky)`

Kratky popis: Skontroluje, ci je nova cesta k policku lepsia.

Detailny popis:

Metoda porovnava novu vypocitanu cenu s tym, co uz mame ulozene v tabulke `ceny`.

Vrati `True`, ak:

- na policko este nemame ziadnu cestu
- nova cena je mensia
- cena je rovnaka, ale nova cesta ma menej krokov

Tato metoda pomaha tomu, aby v `najdi_cestu()` nebola prilis dlha podmienka.

### `poskladaj_cestu(self, predtym)`

Kratky popis: Posklada vyslednu cestu od A do B.

Detailny popis:

Dijkstrov algoritmus si pri hladani uklada do zoznamu `predtym`, odkial sme prisli na kazde policko. Po najdeni ciela sa cesta sklada odzadu:

1. Zacne sa v cieli B.
2. Pozrie sa, z ktoreho policka sme tam prisli.
3. Takto ide spat az po start A.
4. Nakoniec sa zoznam otoci cez `reverse()`, aby cesta isla od A do B.

### `vykresli_policko(self, r, s)`

Kratky popis: Prekresli jedno policko mapy.

Detailny popis:

Metoda zisti, co sa nachadza na konkretnom policku:

- ak je to start, vykresli zelene `A`
- ak je to ciel, vykresli cervene `B`
- ak je to normalny teren, zoberie farbu z objektu terenu
- ak je to policko cesty, zafarbi ho nazlto a vypise cenu

Na zmenu farby a textu pouziva:

```python
self.canvas.itemconfig(...)
```

### `nakresli_mriezku(self)`

Kratky popis: Nakresli celu 2D mriezku.

Detailny popis:

Metoda vytvori vsetky stvorce a texty na canvase. ID stvorcov uklada do `self.stvorce` a ID textov do `self.texty`. Vdaka tomu sa daju policka neskor jednoducho prekreslovat.

Najprv vytvori vsetky graficke objekty a potom zavola `self.vykresli_policko()` pre kazde policko.

### `vymaz_cestu(self)`

Kratky popis: Vymaze staru zltu cestu.

Detailny popis:

Metoda nastavi:

```python
self.cesta = []
self.cisla_cesty = self.prazdne_cisla()
```

Potom prekresli vsetky policka. Pouziva sa vzdy, ked sa zmeni mapa alebo ked sa ide hladat nova cesta.

### `lavy_klik(self, event)`

Kratky popis: Lavym klikom nastavi vybraty teren.

Detailny popis:

Metoda sa spusti po lavom kliknuti do canvasu.

Postup:

1. Ak bezi animacia, nic neurobi.
2. Z pozicie mysi vypocita riadok a stlpec.
3. Skontroluje, ci je klik v mape.
4. Skontroluje, ci sa nekliklo na A alebo B.
5. Do `self.mapa` vlozi vybraty teren.
6. Vymaze staru cestu.
7. Prekresli kliknute policko.

Vybraty teren ziska takto:

```python
self.tereny[self.vybraty_teren.get()]
```

### `pravy_klik(self, event)`

Kratky popis: Pravym klikom vymaze teren na volne policko.

Detailny popis:

Metoda je podobna ako `lavy_klik`, ale namiesto vybrateho terenu nastavi policko na:

```python
self.volne
```

Teda cena bude 0 a policko bude znovu prejazdne.

### `vymaz_mapu(self)`

Kratky popis: Vymaze celu mapu.

Detailny popis:

Metoda sa spusti po kliknuti na tlacidlo `Vymaz mapu`. Vytvori novu prazdnu mapu, vymaze staru cestu a nastavi informacny text.

### `najdi_cestu(self)`

Kratky popis: Najde najlacnejsiu cestu z A do B pomocou Dijkstrovho algoritmu.

Detailny popis:

Toto je najdolezitejsia metoda projektu. Pouziva Dijkstrov algoritmus cez `heapq`. Aby metoda nebola zbytocne dlha, cast prace je rozdelena do pomocnych metod:

- `prazdne_pole()` vytvara pomocne 2D zoznamy
- `susedia()` vracia platnych susedov policka
- `je_lepsia_cesta()` porovnava, ci sa oplati prepisat cenu
- `poskladaj_cestu()` sklada vyslednu cestu z ciela spat na start

Pomocne 2D zoznamy:

- `ceny` - najlepsia najdena cena pre kazde policko
- `kroky` - pocet krokov k policku
- `hotovo` - ci uz bolo policko spracovane
- `predtym` - z ktoreho policka sme prisli

Na zaciatku sa nastavi cena startu na 0:

```python
ceny[self.start[0]][self.start[1]] = 0
kroky[self.start[0]][self.start[1]] = 0
```

Do haldy sa vlozi start:

```python
heapq.heappush(halda, (0, 0, self.start[0], self.start[1]))
```

V halde je ulozene:

```python
(cena, pocet_krokov, riadok, stlpec)
```

Algoritmus stale vybera policko s najmensou cenou. Ak maju dve cesty rovnaku cenu, vyberie tu s mensim poctom krokov.

Pri kazdom policku skusa styri smery:

- dole
- hore
- doprava
- dolava

Sused sa spracuje iba vtedy, ked je v mape a je prejazdny:

```python
if teren.prejazdny and not hotovo[novy_r][novy_s]:
```

Nova cena sa pocita cez cenu terenu:

```python
nova_cena = cena_teraz + teren.cena
```

Ak je cesta k susedovi lepsia, ulozi sa nova cena a zapamata sa predchadzajuce policko.

Ked sa najde ciel, cesta sa posklada pomocou:

```python
vysledok = self.poskladaj_cestu(predtym)
```

Metoda vracia:

```python
return vysledok, ceny[self.ciel[0]][self.ciel[1]]
```

Ak cesta neexistuje, vrati:

```python
return [], None
```

### `priprav_cisla(self, prejdena_cesta)`

Kratky popis: Vypocita priebezne ceny na ceste.

Detailny popis:

Metoda dostane najdenu cestu a postupne scitava ceny terenov. Vytvori 2D zoznam, kde je pri kazdom policku cesty ulozena cena od startu az po dane policko.

Pouziva sa pri vykreslovani zltou farbou, aby sa v polickach zobrazili cisla.

### `start_hladanie(self)`

Kratky popis: Spusti hladanie po kliknuti na `Start`.

Detailny popis:

Metoda je napojena na tlacidlo `Start`.

Postup:

1. Ak bezi animacia, nic neurobi.
2. Vymaze staru cestu.
3. Zavola `self.najdi_cestu()`.
4. Ak cesta neexistuje, vypise spravu.
5. Ak cesta existuje, pripravi cisla cez `self.priprav_cisla()`.
6. Nastavi informacny text.
7. Spusti animaciu cez `self.spusti_animaciu()`.

### `spusti_animaciu(self, nova_cesta)`

Kratky popis: Pripravi cestu na postupne vykreslenie.

Detailny popis:

Metoda nastavi `self.animacia = True`, vynuluje predchadzajucu animaciu a ulozi novu cestu do `self.cesta_animacie`.

Potom zavola:

```python
self.animuj()
```

### `animuj(self)`

Kratky popis: Postupne vykresluje cestu.

Detailny popis:

Metoda sa vola opakovane. V kazdom kroku vezme dalsie policko zo zoznamu `self.cesta_animacie`. Ak to nie je start ani ciel, prida ho do `self.cesta` a prekresli ho zltou farbou.

Na konci zavola samu seba po 70 milisekundach:

```python
self.okno.after(70, self.animuj)
```

Vdaka tomu cesta nevyskoci naraz, ale pekne sa postupne vykresluje.

### `spusti(self)`

Kratky popis: Spusti hlavne okno programu.

Detailny popis:

Metoda zavola:

```python
self.okno.mainloop()
```

To znamena, ze program zacne cakat na udalosti, ako su kliky mysou alebo stlacenie tlacidla.

## 9. Flow celeho programu

```text
hra = Hra()
    -> __init__()
        -> nastavenie premennych
        -> vytvorenie terenov
        -> prazdna_mapa()
        -> prazdne_cisla()
        -> vytvor_okno()
        -> nakresli_mriezku()

hra.spusti()
    -> self.okno.mainloop()
```

Potom program caka na akcie pouzivatela.

### Klikanie do mapy

```text
Lavy klik
    -> lavy_klik()
        -> zmena self.mapa
        -> vymaz_cestu()
        -> vykresli_policko()

Pravy klik
    -> pravy_klik()
        -> nastavenie policka na self.volne
        -> vymaz_cestu()
        -> vykresli_policko()
```

### Spustenie hladania

```text
Tlacidlo Start
    -> start_hladanie()
        -> vymaz_cestu()
        -> najdi_cestu()
        -> priprav_cisla()
        -> spusti_animaciu()
            -> animuj()
                -> vykresli_policko()
```

### Vymazanie mapy

```text
Tlacidlo Vymaz mapu
    -> vymaz_mapu()
        -> prazdna_mapa()
        -> vymaz_cestu()
```

## 10. Dijkstrov algoritmus jednoducho

Mapa sa da brat ako graf:

- kazde policko je jeden vrchol
- pohyb hore, dole, vlavo a vpravo su hrany
- cena hrany zavisi od terenu, na ktory vstupujeme

Dijkstra zacina v bode A s cenou 0. Potom stale vybera policko s najmensou znamou cenou. Z neho skusa ist na susedne policka. Ak najde lacnejsiu cestu k susedovi, ulozi ju.

Ked sa dostane do bodu B, vie najlacnejsiu cestu. Cestu potom posklada spat pomocou zoznamu `predtym`.

## 11. Rozdelenie prace v time

### Filip - Dijkstrov algoritmus

Filip ma na starosti metodu `najdi_cestu()`.

Zodpovedne casti:

- Dijkstrov algoritmus
- pouzitie `heapq`
- zoznamy `ceny`, `kroky`, `hotovo`, `predtym`
- pomocne metody `susedia`, `je_lepsia_cesta`, `poskladaj_cestu`
- kontrola prejazdnosti terenu
- skladanie cesty z ciela spat na start

Co moze Filip povedat:

> Ja som robil Dijkstrov algoritmus v metode `najdi_cestu`. Kazde policko beriem ako vrchol grafu a cena prechodu zavisi od terenu. Pouzil som `heapq`, aby sa vzdy vybralo policko s najmensou cenou.

### Patrik - trieda `Hra` a graficke okno

Patrik ma na starosti objektovu strukturu a okno.

Zodpovedne casti:

- trieda `Hra`
- metoda `__init__`
- metoda `vytvor_okno`
- vytvorenie `tkinter.Tk()`
- vytvorenie `Canvas`
- radio buttony a tlacidla

Co moze Patrik povedat:

> Ja som riesil hlavnu triedu `Hra`. V nej su ulozene vsetky premenne cez `self`, napriklad mapa, canvas a cesta. Tiez som robil vytvorenie okna, tlacidiel a vyberu terenu.

### Dominik - tereny a klikanie mysou

Dominik ma na starosti tereny a ovladanie mapy.

Zodpovedne casti:

- trieda `Teren`
- objekty `volne`, `les`, `voda`, `ohen`, `stena`
- slovnik `self.tereny`
- metoda `lavy_klik`
- metoda `pravy_klik`
- metoda `farba`

Co moze Dominik povedat:

> Ja som riesil tereny a klikanie. Kazdy teren je objekt triedy `Teren`, kde je nazov, cena, farba a prejazdnost. Lavym klikom sa teren vlozi do mapy a pravym klikom sa policko vymaze na volne.

### Nikodem - vykreslovanie mapy a animacia

Nikodem ma na starosti kreslenie mriezky a zobrazenie vysledku.

Zodpovedne casti:

- metoda `nakresli_mriezku`
- metoda `vykresli_policko`
- metoda `vymaz_cestu`
- metoda `priprav_cisla`
- metoda `spusti_animaciu`
- metoda `animuj`
- testovanie vykreslenia cesty

Co moze Nikodem povedat:

> Ja som riesil vykreslovanie mapy a animaciu cesty. Mriezka sa kresli na canvas a najdena cesta sa postupne zobrazuje zltou farbou. V polickach sa vypisuje aj priebezna cena.

## 12. Co povedat pri odovzdani

Projekt je interaktivny program, ktory hlada najrychlejsiu cestu z bodu A do bodu B. Pouzivatel si vie do mapy pridat rozne tereny s roznou cenou. Program je napisany objektovo - hlavna cast je v triede `Hra` a tereny su objekty triedy `Teren`. Po stlaceni `Start` sa spusti Dijkstrov algoritmus, ktory najde cestu s najmensou celkovou cenou. Vysledna cesta sa postupne vykresli zltou farbou.

## 13. Mozne vylepsenia

- vyber bodu A a B mysou
- ulozenie mapy do suboru
- nahodne generovanie prekazok
- nastavenie rychlosti animacie
- viac typov terenu
- zobrazenie poctu krokov
