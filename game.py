import heapq
import tkinter


class Teren:
    def __init__(self, nazov, cena, farba, prejazdny):
        self.nazov = nazov
        self.cena = cena
        self.farba = farba
        self.prejazdny = prejazdny


class Hra:
    def __init__(self):
        self.riadky = 20
        self.stlpce = 30
        self.velkost = 30

        self.start = [0, 0]
        self.ciel = [self.riadky - 1, self.stlpce - 1]

        self.volne = Teren("Volne", 0, "#f2f2f2", True)
        self.les = Teren("Les", 5, "#66bb6a", True)
        self.voda = Teren("Voda", 10, "#42a5f5", True)
        self.ohen = Teren("Ohen", 20, "#ef5350", True)
        self.stena = Teren("Stena", 999, "#424242", False)

        self.tereny = {
            "volne": self.volne,
            "les": self.les,
            "voda": self.voda,
            "ohen": self.ohen,
            "stena": self.stena,
        }

        self.animacia = False
        self.mapa = self.prazdna_mapa()
        self.cesta = []
        self.cisla_cesty = self.prazdne_cisla()
        self.cesta_animacie = []
        self.miesto_animacie = 0
        self.celkova_cena = 0

        self.okno = tkinter.Tk()
        self.okno.title("Najrychlejsia cesta A -> B")

        self.vybraty_teren = tkinter.StringVar()
        self.vybraty_teren.set("les")

        self.info = tkinter.StringVar()
        self.info.set("Nastav teren a klikni na Start.")

        self.stvorce = []
        self.texty = []

        self.vytvor_okno()
        self.nakresli_mriezku()

    def prazdna_mapa(self):
        nova_mapa = []
        for i in range(self.riadky):
            riadok = []
            for j in range(self.stlpce):
                riadok.append(self.volne)
            nova_mapa.append(riadok)
        return nova_mapa

    def prazdne_cisla(self):
        pole = []
        for i in range(self.riadky):
            riadok = []
            for j in range(self.stlpce):
                riadok.append("")
            pole.append(riadok)
        return pole

    def prazdne_pole(self, hodnota):
        pole = []
        for i in range(self.riadky):
            riadok = []
            for j in range(self.stlpce):
                riadok.append(hodnota)
            pole.append(riadok)
        return pole

    def vytvor_okno(self):
        panel = tkinter.Frame(self.okno, padx=8, pady=8)
        panel.pack(fill="x")

        tkinter.Label(panel, text="Vyber teren:").pack(side="left")
        tkinter.Radiobutton(panel, text="Les (5)", variable=self.vybraty_teren, value="les").pack(side="left")
        tkinter.Radiobutton(panel, text="Voda (10)", variable=self.vybraty_teren, value="voda").pack(side="left")
        tkinter.Radiobutton(panel, text="Ohen (20)", variable=self.vybraty_teren, value="ohen").pack(side="left")
        tkinter.Radiobutton(panel, text="Stena (999)", variable=self.vybraty_teren, value="stena").pack(side="left")
        tkinter.Radiobutton(panel, text="Volne (0)", variable=self.vybraty_teren, value="volne").pack(side="left")

        tkinter.Button(panel, text="Start", command=self.start_hladanie).pack(side="left", padx=8)
        tkinter.Button(panel, text="Vymaz mapu", command=self.vymaz_mapu).pack(side="left")

        tkinter.Label(self.okno, textvariable=self.info, anchor="w", padx=8).pack(fill="x")
        tkinter.Label(
            self.okno,
            text="Lave tlacidlo nastavi teren, prave tlacidlo vymaze policko.",
            anchor="w",
            padx=8,
        ).pack(fill="x")

        self.canvas = tkinter.Canvas(
            self.okno,
            width=self.stlpce * self.velkost,
            height=self.riadky * self.velkost,
            bg="white",
            highlightthickness=0,
        )
        self.canvas.pack(padx=8, pady=8)
        self.canvas.bind("<Button-1>", self.lavy_klik)
        self.canvas.bind("<Button-3>", self.pravy_klik)

        self.okno.resizable(False, False)

    def farba(self, teren):
        return teren.farba

    def je_vnutri(self, r, s):
        if 0 <= r < self.riadky and 0 <= s < self.stlpce:
            return True
        return False

    def susedia(self, r, s):
        smery = [[1, 0], [-1, 0], [0, 1], [0, -1]]
        vysledok = []

        for smer in smery:
            novy_r = r + smer[0]
            novy_s = s + smer[1]

            if self.je_vnutri(novy_r, novy_s):
                vysledok.append([novy_r, novy_s])

        return vysledok

    def je_lepsia_cesta(self, ceny, kroky, r, s, nova_cena, nove_kroky):
        if ceny[r][s] is None:
            return True
        if nova_cena < ceny[r][s]:
            return True
        if nova_cena == ceny[r][s] and nove_kroky < kroky[r][s]:
            return True
        return False

    def poskladaj_cestu(self, predtym):
        vysledok = []
        bod = [self.ciel[0], self.ciel[1]]

        while bod is not None:
            vysledok.append(bod)
            if bod == self.start:
                break
            bod = predtym[bod[0]][bod[1]]

        vysledok.reverse()
        return vysledok

    def vykresli_policko(self, r, s):
        pozicia = [r, s]

        if pozicia == self.start:
            f = "#2e7d32"
            napis = "A"
            farba_textu = "white"
        elif pozicia == self.ciel:
            f = "#c62828"
            napis = "B"
            farba_textu = "white"
        else:
            f = self.farba(self.mapa[r][s])
            napis = ""
            farba_textu = "black"

            if pozicia in self.cesta:
                f = "#ffd54f"
                napis = str(self.cisla_cesty[r][s])

        self.canvas.itemconfig(self.stvorce[r][s], fill=f)
        self.canvas.itemconfig(self.texty[r][s], text=napis, fill=farba_textu)

    def nakresli_mriezku(self):
        for r in range(self.riadky):
            riadok_stvorce = []
            riadok_texty = []
            for s in range(self.stlpce):
                x = s * self.velkost
                y = r * self.velkost
                stvorec = self.canvas.create_rectangle(
                    x, y, x + self.velkost, y + self.velkost, fill="white", outline="#cccccc"
                )
                text = self.canvas.create_text(
                    x + self.velkost / 2,
                    y + self.velkost / 2,
                    text="",
                    font=("Arial", 9, "bold"),
                )
                riadok_stvorce.append(stvorec)
                riadok_texty.append(text)
            self.stvorce.append(riadok_stvorce)
            self.texty.append(riadok_texty)

        for r in range(self.riadky):
            for s in range(self.stlpce):
                self.vykresli_policko(r, s)

    def vymaz_cestu(self):
        self.cesta = []
        self.cisla_cesty = self.prazdne_cisla()
        for r in range(self.riadky):
            for s in range(self.stlpce):
                self.vykresli_policko(r, s)

    def lavy_klik(self, event):
        if self.animacia:
            return

        r = event.y // self.velkost
        s = event.x // self.velkost

        if not self.je_vnutri(r, s):
            return
        if [r, s] == self.start or [r, s] == self.ciel:
            return

        self.mapa[r][s] = self.tereny[self.vybraty_teren.get()]
        self.vymaz_cestu()
        self.vykresli_policko(r, s)

    def pravy_klik(self, event):
        if self.animacia:
            return

        r = event.y // self.velkost
        s = event.x // self.velkost

        if not self.je_vnutri(r, s):
            return
        if [r, s] == self.start or [r, s] == self.ciel:
            return

        self.mapa[r][s] = self.volne
        self.vymaz_cestu()
        self.vykresli_policko(r, s)

    def vymaz_mapu(self):
        if self.animacia:
            return

        self.mapa = self.prazdna_mapa()
        self.vymaz_cestu()
        self.info.set("Mapa bola vymazana. Nastav teren a klikni na Start.")

    def najdi_cestu(self):
        ceny = self.prazdne_pole(None)
        kroky = self.prazdne_pole(None)
        hotovo = self.prazdne_pole(False)
        predtym = self.prazdne_pole(None)

        ceny[self.start[0]][self.start[1]] = 0
        kroky[self.start[0]][self.start[1]] = 0

        halda = []
        heapq.heappush(halda, (0, 0, self.start[0], self.start[1]))

        # Dijkstrov algoritmus cez heapq.
        while len(halda) > 0:
            cena_teraz, kroky_teraz, r, s = heapq.heappop(halda)

            if hotovo[r][s]:
                continue

            hotovo[r][s] = True

            if [r, s] == self.ciel:
                break

            for novy_r, novy_s in self.susedia(r, s):
                teren = self.mapa[novy_r][novy_s]

                if not teren.prejazdny or hotovo[novy_r][novy_s]:
                    continue

                nova_cena = cena_teraz + teren.cena
                nove_kroky = kroky_teraz + 1

                if self.je_lepsia_cesta(ceny, kroky, novy_r, novy_s, nova_cena, nove_kroky):
                    ceny[novy_r][novy_s] = nova_cena
                    kroky[novy_r][novy_s] = nove_kroky
                    predtym[novy_r][novy_s] = [r, s]
                    heapq.heappush(halda, (nova_cena, nove_kroky, novy_r, novy_s))

        if ceny[self.ciel[0]][self.ciel[1]] is None:
            return [], None

        vysledok = self.poskladaj_cestu(predtym)
        return vysledok, ceny[self.ciel[0]][self.ciel[1]]

    def priprav_cisla(self, prejdena_cesta):
        cisla = self.prazdne_cisla()
        sucet = 0

        for i in range(len(prejdena_cesta)):
            r = prejdena_cesta[i][0]
            s = prejdena_cesta[i][1]

            if i > 0:
                sucet = sucet + self.mapa[r][s].cena
            cisla[r][s] = sucet

        return cisla, sucet

    def start_hladanie(self):
        if self.animacia:
            return

        self.vymaz_cestu()
        nova_cesta, cena = self.najdi_cestu()

        if len(nova_cesta) == 0:
            self.info.set("Cesta neexistuje. Skus upravit prekazky.")
            return

        self.cisla_cesty, self.celkova_cena = self.priprav_cisla(nova_cesta)
        self.info.set("Najdena cesta. Celkova cena: " + str(cena) + ".")
        self.spusti_animaciu(nova_cesta)

    def spusti_animaciu(self, nova_cesta):
        self.animacia = True
        self.cesta_animacie = []
        self.miesto_animacie = 0

        for bod in nova_cesta:
            self.cesta_animacie.append(bod)

        self.animuj()

    def animuj(self):
        if self.miesto_animacie >= len(self.cesta_animacie):
            self.animacia = False
            self.info.set("Hotovo. Najrychlejsia trasa ma cenu " + str(self.celkova_cena) + ".")
            return

        bod = self.cesta_animacie[self.miesto_animacie]

        if bod != self.start and bod != self.ciel:
            self.cesta.append(bod)
            self.vykresli_policko(bod[0], bod[1])

        self.miesto_animacie = self.miesto_animacie + 1
        self.okno.after(70, self.animuj)

    def spusti(self):
        self.okno.mainloop()


hra = Hra()
hra.spusti()
