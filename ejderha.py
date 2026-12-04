"""
EJDERHA - Fareyi takip eden, ates puskurten iskelet ejderha
Calistirmak icin:  python ejderha.py
Ekstra kutuphane gerekmez (tkinter Python ile birlikte gelir).

KONTROLLER
  Fare ............ ejderha fareyi takip eder (durursan ejderha dans eder)
  Sol tik (basili)  ates puskurtur
  Bosluk .......... ates yagmuru
  1-5 ............. renk temasi (Altin, Neon Mavi, Ates, Mor, Gokkusagi)
  R ............... ejderhayi sifirla
  ESC ............. kapat
"""
import colorsys
import math
import random
import time
import tkinter as tk
import tkinter.font as tkfont

# ----------------------------- AYARLAR -----------------------------
GENISLIK = 1000
TUVAL_YUKSEKLIK = 540
TERMINAL_SATIR = 8
OMURGA = 72                 # omurga parca sayisi
TAKIP_HIZI = 0.11           # ejderhanin fareyi takip hizi (0.05 yavas, 0.2 hizli)
PARCACIK_SINIRI = 380
ARKA = "#04050d"
# --------------------------------------------------------------------

TEMALAR = [
    {"ad": "Altın Ejderha", "bas": "#fff1b0", "son": "#a35f12", "hale": "#ffb000",
     "kaburga": "#ffe9a8", "kanat": "#ffd166", "zar": "#4a2f00", "goz": "#ff3b1f",
     "parilti": ["#ffffff", "#ffe9a8", "#ffd166"],
     "alev": ["#ffffff", "#fff0a0", "#ffb02e", "#ff5a1f", "#4a1408"]},
    {"ad": "Neon Mavi", "bas": "#c9f9ff", "son": "#0a4dff", "hale": "#00d5ff",
     "kaburga": "#e8fdff", "kanat": "#5ee7ff", "zar": "#00314d", "goz": "#ff2bd6",
     "parilti": ["#ffffff", "#9af3ff", "#5ee7ff"],
     "alev": ["#ffffff", "#c8f7ff", "#3cc8ff", "#1a50ff", "#0b1a55"]},
    {"ad": "Ateş Ruhu", "bas": "#ffd9a8", "son": "#a01010", "hale": "#ff3300",
     "kaburga": "#ffe0c0", "kanat": "#ff7a3c", "zar": "#4a0a00", "goz": "#ffff66",
     "parilti": ["#ffffff", "#ffd29a", "#ff9a4a"],
     "alev": ["#ffffff", "#ffe08a", "#ff8a1f", "#d4260f", "#3a0a08"]},
    {"ad": "Mor Büyü", "bas": "#f3d2ff", "son": "#5a1aa8", "hale": "#c04bff",
     "kaburga": "#f8e8ff", "kanat": "#d58cff", "zar": "#2a0a4a", "goz": "#7dffb0",
     "parilti": ["#ffffff", "#f0c8ff", "#c04bff"],
     "alev": ["#ffffff", "#f6d8ff", "#c04bff", "#7a1fd0", "#220a3c"]},
    {"ad": "Gökkuşağı", "gokkusagi": True, "bas": "#ffffff", "son": "#ff8800",
     "hale": "#ff00aa", "kaburga": "#ffffff", "kanat": "#ffcc00", "zar": "#222244",
     "goz": "#ffffff",
     "parilti": ["#ffffff", "#ffd1ff", "#d1fff4"],
     "alev": ["#ffffff", "#fff0a0", "#ff9a2e", "#ff3a8a", "#2a0a3a"]},
]

OMURGA_ARALIK = [12.5 - 7.5 * (i / OMURGA) ** 0.8 for i in range(OMURGA)]
KABURGA_IDX = list(range(4, 46, 2))
KABURGA_UZUNLUK = [10 + 34 * math.exp(-(((i - 16) / 14) ** 2)) for i in KABURGA_IDX]
TUY_SAYISI = 11
KANAT_TANIMI = ((9, 210, 0.0), (23, 110, 0.8))   # (omurga no, kanat boyu, faz)


def hex_rgb(h):
    return int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16)


def karistir(a, b, t):
    t = max(0.0, min(1.0, t))
    ra, ga, ba = hex_rgb(a)
    rb, gb, bb = hex_rgb(b)
    return "#%02x%02x%02x" % (int(ra + (rb - ra) * t), int(ga + (gb - ga) * t),
                               int(ba + (bb - ba) * t))


def hsv_hex(h, s, v):
    r, g, b = colorsys.hsv_to_rgb(h % 1.0, max(0, min(1, s)), max(0, min(1, v)))
    return "#%02x%02x%02x" % (int(r * 255), int(g * 255), int(b * 255))


def tema_renk(tema, anahtar, t=0.0, oran=0.0):
    if tema.get("gokkusagi"):
        h = t * 0.10 + oran * 0.55
        tablo = {"bas": (h, 0.35, 1.0), "son": (h, 0.9, 0.7), "hale": (h, 0.95, 0.9),
                 "kaburga": (h + 0.02, 0.3, 1.0), "kanat": (h, 0.75, 1.0),
                 "zar": (h, 0.9, 0.28)}
        if anahtar in tablo:
            return hsv_hex(*tablo[anahtar])
    return tema[anahtar]


def govde_renk(tema, oran, t):
    if tema.get("gokkusagi"):
        return hsv_hex(t * 0.10 + oran * 0.55, 0.35 + 0.55 * oran, 1 - 0.3 * oran)
    return karistir(tema["bas"], tema["son"], oran ** 0.8)


def alev_renk(liste, f):
    f = max(0.0, min(0.999, f))
    x = f * (len(liste) - 1)
    i = int(x)
    return karistir(liste[i], liste[i + 1], x - i)


class Ejderha:
    def __init__(self, cv):
        self.cv = cv
        self.sifirla()
        mk = cv.create_polygon
        gecici = (0, 0, 1, 1, 2, 2)
        # ----- kanatlar (govdenin arkasinda) -----
        self.kanatlar = []
        for idx, boy, faz in KANAT_TANIMI:
            for yon in (-1, 1):
                zar = mk(*gecici, fill="", outline="", stipple="gray25")
                tuyler = [cv.create_line(0, 0, 1, 1, 2, 2, smooth=True, width=2 if boy > 150 else 1.6,
                                         capstyle="round") for _ in range(TUY_SAYISI)]
                self.kanatlar.append({"idx": idx, "boy": boy, "faz": faz, "yon": yon,
                                      "zar": zar, "tuyler": tuyler})
        # ----- kaburgalar -----
        self.kaburgalar = []
        for _ in KABURGA_IDX:
            self.kaburgalar.append([cv.create_line(0, 0, 1, 1, 2, 2, smooth=True, width=2,
                                                   capstyle="round") for _ in (0, 1)])
        # ----- govde: isik halesi + parcalar -----
        self.hale_dis = mk(*gecici, fill="", outline="", stipple="gray12")
        self.hale_ic = mk(*gecici, fill="", outline="", stipple="gray25")
        self.parcalar = [mk(0, 0, 1, 1, 2, 2, 3, 3, fill="#000000", outline="#000000")
                         for _ in range(OMURGA - 1)]
        self.isaretler = [cv.create_line(0, 0, 1, 1, width=2, capstyle="round")
                          for _ in range(1, OMURGA - 3, 2)]
        # ----- kuyruk ucu -----
        self.kuyruk_ucu = mk(0, 0, 1, 1, 2, 2, 3, 3, fill="", outline="", width=1)
        # ----- bas -----
        self.biyiklar = [cv.create_line(0, 0, 1, 1, 2, 2, 3, 3, smooth=True, width=1.5) for _ in (0, 1)]
        self.boynuzlar = [cv.create_line(0, 0, 1, 1, 2, 2, smooth=True, width=3,
                                         capstyle="round") for _ in (0, 1)]
        self.bas = mk(*gecici, fill="", outline="", width=1)
        self.goz_hale = [cv.create_oval(0, 0, 1, 1, fill="", outline="", stipple="gray25") for _ in (0, 1)]
        self.goz = [cv.create_oval(0, 0, 1, 1, fill="", outline="") for _ in (0, 1)]
        self.gozbebegi = [cv.create_oval(0, 0, 1, 1, fill="#ffffff", outline="") for _ in (0, 1)]
        self.agiz = (0, 0)
        self.yon = (1, 0)
        self.hiz = 0.0

    def sifirla(self):
        self.p = [(GENISLIK / 2 - i * 8.0, TUVAL_YUKSEKLIK / 2) for i in range(OMURGA)]
        self.cizim = [(0, 0, 1, 0, 0, 1, 1)] * OMURGA

    # --------------------------------------------------------------
    def hareket(self, hedef):
        hx, hy = self.p[0]
        dx, dy = hedef[0] - hx, hedef[1] - hy
        mesafe = math.hypot(dx, dy)
        adim = min(mesafe * TAKIP_HIZI, 26.0)
        if mesafe > 0.001:
            hx += dx / mesafe * adim
            hy += dy / mesafe * adim
        hx = max(20, min(GENISLIK - 20, hx))
        hy = max(20, min(TUVAL_YUKSEKLIK - 20, hy))
        self.hiz = adim
        self.p[0] = (hx, hy)
        for i in range(1, OMURGA):
            ax, ay = self.p[i - 1]
            bx, by = self.p[i]
            dx, dy = bx - ax, by - ay
            d = math.hypot(dx, dy) or 1e-6
            k = OMURGA_ARALIK[i] / d
            self.p[i] = (ax + dx * k, ay + dy * k)

    def genislik(self, i):
        oran = i / (OMURGA - 1)
        w = 1.5 + 11.0 * (1 - oran) ** 1.3
        return w * min(1.0, 0.55 + 0.45 * min(1.0, i / 4.0))

    def geometri(self, t):
        """Omurga noktalarindan dalgali cizim noktalarini ve yonleri hesaplar."""
        enerji = 0.4 + min(1.0, self.hiz / 12.0)
        sonuc = []
        for i, (x, y) in enumerate(self.p):
            a = self.p[max(i - 1, 0)]
            b = self.p[min(i + 1, OMURGA - 1)]
            dx, dy = a[0] - b[0], a[1] - b[1]
            l = math.hypot(dx, dy) or 1.0
            dx, dy = dx / l, dy / l
            nx, ny = -dy, dx
            dalga = math.sin(t * 5.0 - i * 0.42) * min(1.0, i / 12.0) * (1.5 + 6.0 * i / OMURGA) * enerji
            sonuc.append((x + nx * dalga, y + ny * dalga, dx, dy, nx, ny, self.genislik(i)))
        self.cizim = sonuc
        self.yon = (sonuc[0][2], sonuc[0][3])
        x, y, dx, dy, nx, ny, w = sonuc[0]
        self.agiz = (x + dx * 32, y + dy * 32)

    # --------------------------------------------------------------
    def ciz(self, tema, t):
        cv = self.cv
        self.geometri(t)
        g = self.cizim
        n = OMURGA

        # --- kanatlar ---
        cirpma_hizi = 4.0 + self.hiz * 0.18
        for k in self.kanatlar:
            x, y, dx, dy, nx, ny, w = g[k["idx"]]
            yon = k["yon"]
            cirp = math.sin(t * cirpma_hizi + k["faz"])
            geri = math.atan2(-dy, -dx)
            ya = geri + yon * math.pi / 2
            kx, ky = x + math.cos(ya) * w, y + math.sin(ya) * w
            on, arka = 1.45 + 0.5 * cirp, 0.35 + 0.15 * cirp
            uclar = []
            kanat_renk = tema_renk(tema, "kanat", t, k["idx"] / n)
            zar_renk = tema_renk(tema, "zar", t, k["idx"] / n)
            for j, tuy in enumerate(k["tuyler"]):
                u = j / (TUY_SAYISI - 1)
                a = geri + yon * (on * (1 - u) + arka * u)
                boy = k["boy"] * (0.42 + 0.58 * (1 - u) ** 0.7) * (1 + 0.04 * math.sin(t * 8 + j))
                ex, ey = kx + math.cos(a) * boy, ky + math.sin(a) * boy
                mx = kx + math.cos(a - yon * 0.10) * boy * 0.55
                my = ky + math.sin(a - yon * 0.10) * boy * 0.55
                cv.coords(tuy, kx, ky, mx, my, ex, ey)
                cv.itemconfig(tuy, fill=karistir(kanat_renk, zar_renk, u * 0.6))
                uclar.append((ex, ey))
            poli = [kx, ky]
            for ex, ey in uclar:
                poli += [ex, ey]
            cv.coords(k["zar"], *poli)
            cv.itemconfig(k["zar"], fill=zar_renk)
            k["uclar"] = uclar

        # --- kaburgalar ---
        for r, i in enumerate(KABURGA_IDX):
            x, y, dx, dy, nx, ny, w = g[i]
            boy = KABURGA_UZUNLUK[r] * (1 + 0.07 * math.sin(t * 3 + r))
            renk = karistir(tema_renk(tema, "kaburga", t, i / n), ARKA, 0.25 + 0.2 * (i / n))
            for s, oge in zip((-1, 1), self.kaburgalar[r]):
                vx, vy = nx * s, ny * s
                cv.coords(oge,
                          x + vx * w * 0.6, y + vy * w * 0.6,
                          x + vx * boy * 0.62 - dx * boy * 0.10, y + vy * boy * 0.62 - dy * boy * 0.10,
                          x + vx * boy * 0.95 - dx * boy * 0.55, y + vy * boy * 0.95 - dy * boy * 0.55)
                cv.itemconfig(oge, fill=renk)

        # --- govde halesi ---
        def kenar(olcek):
            sol, sag = [], []
            for (x, y, dx, dy, nx, ny, w) in g:
                sol += [x + nx * w * olcek, y + ny * w * olcek]
                sag += [x - nx * w * olcek, y - ny * w * olcek]
            sag_ters = []
            for q in range(len(sag) - 2, -2, -2):
                sag_ters += [sag[q], sag[q + 1]]
            return sol + sag_ters
        hale = tema_renk(tema, "hale", t, 0.0)
        cv.coords(self.hale_dis, *kenar(2.6))
        cv.coords(self.hale_ic, *kenar(1.6))
        cv.itemconfig(self.hale_dis, fill=hale)
        cv.itemconfig(self.hale_ic, fill=hale)

        # --- govde parcalari (akan isik dalgasi ile) ---
        for i in range(n - 1):
            x1, y1, _, _, nx1, ny1, w1 = g[i]
            x2, y2, _, _, nx2, ny2, w2 = g[i + 1]
            oran = i / (n - 1)
            renk = govde_renk(tema, oran, t)
            nabiz = max(0.0, math.sin(i * 0.28 - t * 6.0)) ** 4
            renk = karistir(renk, "#ffffff", 0.55 * nabiz)
            cv.coords(self.parcalar[i], x1 + nx1 * w1, y1 + ny1 * w1, x2 + nx2 * w2, y2 + ny2 * w2,
                      x2 - nx2 * w2, y2 - ny2 * w2, x1 - nx1 * w1, y1 - ny1 * w1)
            cv.itemconfig(self.parcalar[i], fill=renk, outline=renk)

        # --- omurga halkalari ---
        for q, oge in enumerate(self.isaretler):
            i = 1 + q * 2
            x, y, dx, dy, nx, ny, w = g[i]
            cv.coords(oge, x + nx * w * 1.05, y + ny * w * 1.05, x - nx * w * 1.05, y - ny * w * 1.05)
            cv.itemconfig(oge, fill=karistir(tema_renk(tema, "kaburga", t, i / n), ARKA, 0.35))

        # --- kuyruk ucu ---
        x, y, dx, dy, nx, ny, w = g[n - 1]
        cv.coords(self.kuyruk_ucu,
                  x - dx * 20, y - dy * 20, x + nx * 8, y + ny * 8,
                  x + dx * 4, y + dy * 4, x - nx * 8, y - ny * 8)
        cv.itemconfig(self.kuyruk_ucu, fill=tema_renk(tema, "hale", t, 1.0),
                      outline=tema_renk(tema, "kaburga", t, 1.0))

        # --- bas ---
        x, y, fx, fy, qx, qy, w = g[0]

        def P(a, b):
            return x + fx * a + qx * b, y + fy * a + qy * b
        sekil = [(32, 0), (22, 5.5), (10, 11), (-4, 12), (-14, 8),
                 (-14, -8), (-4, -12), (10, -11), (22, -5.5)]
        nok = []
        for a, b in sekil:
            nok += list(P(a, b))
        bas_renk = karistir(tema_renk(tema, "bas", t, 0.0), "#ffffff", 0.25)
        cv.coords(self.bas, *nok)
        cv.itemconfig(self.bas, fill=bas_renk, outline=tema_renk(tema, "kaburga", t, 0.0))
        for s, oge in zip((-1, 1), self.boynuzlar):
            cv.coords(oge, *P(-2, 9 * s), *P(-14, 15 * s), *P(-31, 20 * s))
            cv.itemconfig(oge, fill=tema_renk(tema, "kaburga", t, 0.0))
        for s, oge in zip((-1, 1), self.biyiklar):
            dal = math.sin(t * 3.0 + s) * 10
            cv.coords(oge, *P(24, 3.5 * s), *P(10, 22 * s + dal * 0.3 * s), *P(-20, 34 * s + dal * s),
                      *P(-50, 28 * s + dal * 1.4 * s))
            cv.itemconfig(oge, fill=tema_renk(tema, "hale", t, 0.0))
        goz = tema["goz"]
        for s, hale_o, goz_o, bebek in zip((-1, 1), self.goz_hale, self.goz, self.gozbebegi):
            ex, ey = P(9, 6.5 * s)
            cv.coords(hale_o, ex - 7, ey - 7, ex + 7, ey + 7)
            cv.coords(goz_o, ex - 3.4, ey - 3.4, ex + 3.4, ey + 3.4)
            px, py = P(10.5, 6.5 * s)
            cv.coords(bebek, px - 1.3, py - 1.3, px + 1.3, py + 1.3)
            cv.itemconfig(hale_o, fill=goz)
            cv.itemconfig(goz_o, fill=goz)

    def kanat_uclari(self):
        sonuc = []
        for k in self.kanatlar:
            sonuc += k.get("uclar", [])
        return sonuc


class Sahne:
    def __init__(self, kok):
        self.kok = kok
        kok.title("Ejderha")
        kok.resizable(False, False)
        kok.configure(bg="#0b0f14")
        aileler = set(tkfont.families())
        self.mono = next((f for f in ("Cascadia Mono", "Consolas", "Menlo", "DejaVu Sans Mono", "Courier New")
                          if f in aileler), "Courier")

        self.cv = tk.Canvas(kok, width=GENISLIK, height=TUVAL_YUKSEKLIK, bg=ARKA,
                            highlightthickness=0, cursor="none")
        self.cv.pack()
        self.tema_no = 0
        self.tema = TEMALAR[0]
        self.fare = (GENISLIK / 2, TUVAL_YUKSEKLIK / 2)
        self.son_hareket = -10.0
        self.ates = False
        self.kare = 0
        self.t0 = time.perf_counter()
        self.fps = 0
        self.fps_sayac = 0
        self.fps_zaman = self.t0

        self.arka_plan_olustur()
        self.isaretci = [self.cv.create_oval(0, 0, 1, 1, outline="#ffffff", width=2, dash=(4, 4)),
                         self.cv.create_oval(0, 0, 1, 1, outline="", fill="#ffffff")]
        self.ejderha = Ejderha(self.cv)
        self.parcaciklar = []
        self.bos = []
        for _ in range(PARCACIK_SINIRI):
            self.bos.append(self.cv.create_oval(0, 0, 1, 1, fill="", outline="", state=tk.HIDDEN))

        self.terminal_hazirla()

        self.cv.bind("<Motion>", self.fare_hareket)
        self.cv.bind("<B1-Motion>", self.fare_hareket)
        self.cv.bind("<ButtonPress-1>", self.tik_bas)
        self.cv.bind("<ButtonRelease-1>", self.tik_birak)
        kok.bind("<Escape>", lambda e: kok.destroy())
        kok.bind("<space>", lambda e: self.ates_yagmuru())
        kok.bind("<Key>", self.tus)

        self.giris_baslat()
        self.dongu()

    # ------------------------- arka plan -------------------------
    def arka_plan_olustur(self):
        cv = self.cv
        bant = 36
        for k in range(bant):
            y0 = k * TUVAL_YUKSEKLIK / bant
            renk = karistir("#02030a", "#150a22", (k / bant) ** 1.3)
            cv.create_rectangle(0, y0, GENISLIK, y0 + TUVAL_YUKSEKLIK / bant + 1, fill=renk, outline="")
        # ay
        ax, ay = GENISLIK - 150, 85
        for r, renk in ((78, "#0d1024"), (62, "#131833"), (48, "#1b2244")):
            cv.create_oval(ax - r, ay - r, ax + r, ay + r, fill=renk, outline="")
        cv.create_oval(ax - 32, ay - 32, ax + 32, ay + 32, fill="#ebe8da", outline="")
        for dx, dy, r in ((-10, -8, 7), (9, 6, 9), (-4, 14, 5), (12, -14, 4)):
            cv.create_oval(ax + dx - r, ay + dy - r, ax + dx + r, ay + dy + r, fill="#d3cfbd", outline="")
        # yildizlar
        self.yildizlar = []
        for _ in range(150):
            x, y = random.uniform(0, GENISLIK), random.uniform(0, TUVAL_YUKSEKLIK)
            r = random.choice((0.8, 1, 1, 1.4, 1.9))
            oge = cv.create_oval(x - r, y - r, x + r, y + r, fill="#222244", outline="")
            self.yildizlar.append((oge, random.uniform(0, 6.28), random.uniform(0.8, 3.0)))

    # --------------------------- terminal ---------------------------
    def terminal_hazirla(self):
        cerceve = tk.Frame(self.kok, bg="#0b0f14")
        cerceve.pack(fill="x")
        baslik = tk.Canvas(cerceve, width=GENISLIK, height=28, bg="#161b22", highlightthickness=0)
        baslik.pack(fill="x")
        for i, renk in enumerate(("#ff5f56", "#ffbd2e", "#27c93f")):
            baslik.create_oval(14 + i * 22, 8, 26 + i * 22, 20, fill=renk, outline="")
        baslik.create_text(GENISLIK / 2, 14, text="ejderha.py — terminal", fill="#8b949e",
                           font=(self.mono, 10))
        self.term = tk.Text(cerceve, height=TERMINAL_SATIR, bg="#0b0f14", fg="#c9d1d9",
                            font=(self.mono, 10), bd=0, highlightthickness=0, padx=14, pady=8,
                            wrap="none", cursor="arrow", insertwidth=0)
        self.term.pack(fill="x")
        for ad, renk in (("istem", "#7ee787"), ("komut", "#ffffff"), ("ok", "#3fb950"),
                         ("bilgi", "#58a6ff"), ("uyari", "#d29922"), ("ates", "#ff7b72"),
                         ("tema", "#d2a8ff"), ("normal", "#c9d1d9"), ("canli", "#79c0ff")):
            self.term.tag_configure(ad, foreground=renk)
        self.term.mark_set("canli", "end-1c")
        self.term.mark_gravity("canli", "left")
        self.term.config(state="disabled")
        self.canli_acik = False

    def ekle(self, metin, etiket="normal"):
        t = self.term
        t.config(state="normal")
        t.delete("canli", "end-1c")
        t.insert("end-1c", metin, etiket)
        t.mark_set("canli", "end-1c")
        t.mark_gravity("canli", "left")
        t.see("end")
        satir = int(t.index("end-1c").split(".")[0])
        if satir > 300:
            t.delete("1.0", "60.0")
        t.config(state="disabled")

    def canli_yaz(self, metin):
        if not self.canli_acik:
            return
        t = self.term
        t.config(state="normal")
        t.delete("canli", "end-1c")
        t.insert("canli", metin, "canli")
        t.config(state="disabled")

    def giris_baslat(self):
        self.ekle("ejderha@bilgisayar:~$ ", "istem")
        self.harf_yaz("python ejderha.py", 0)

    def harf_yaz(self, s, i):
        if i < len(s):
            self.ekle(s[i], "komut")
            self.kok.after(55, lambda: self.harf_yaz(s, i + 1))
        else:
            self.ekle("\n", "komut")
            self.kok.after(300, lambda: self.giris_satiri(0))

    def giris_satiri(self, i):
        satirlar = [
            ("[ OK ] ", "ok", "Pencere hazır: %dx%d" % (GENISLIK, TUVAL_YUKSEKLIK)),
            ("[ OK ] ", "ok", "Omurga oluşturuldu: %d parça" % OMURGA),
            ("[ OK ] ", "ok", "Kanatlar takıldı: 2 çift, %d tüy" % (TUY_SAYISI * 4)),
            ("[ OK ] ", "ok", "Fare takibi aktif"),
            ("[BİLGİ] ", "bilgi", "Fare: yönlendir | Sol tık (basılı): ateş | Boşluk: ateş yağmuru"),
            ("[BİLGİ] ", "bilgi", "1-5: renk teması | R: sıfırla | ESC: çıkış"),
        ]
        if i < len(satirlar):
            bas, etiket, metin = satirlar[i]
            self.ekle(bas, etiket)
            self.ekle(metin + "\n", "normal")
            self.kok.after(260, lambda: self.giris_satiri(i + 1))
        else:
            self.canli_acik = True

    # ---------------------------- girdiler ----------------------------
    def fare_hareket(self, e):
        self.fare = (e.x, e.y)
        self.son_hareket = time.perf_counter() - self.t0

    def tik_bas(self, e):
        self.fare_hareket(e)
        self.ates = True
        for _ in range(40):
            a = random.uniform(0, 2 * math.pi)
            v = random.uniform(1.5, 6)
            self.parcacik(e.x, e.y, math.cos(a) * v, math.sin(a) * v, random.randint(20, 45),
                          random.uniform(1.5, 3.2), "kivilcim", random.choice(self.tema["parilti"]))
        if self.canli_acik:
            self.ekle("[ATEŞ] ", "ates")
            self.ekle("Alev püskürtülüyor  x=%d y=%d\n" % (e.x, e.y), "normal")

    def tik_birak(self, e):
        self.ates = False

    def tus(self, e):
        if e.char in ("1", "2", "3", "4", "5"):
            self.tema_no = int(e.char) - 1
            self.tema = TEMALAR[self.tema_no]
            if self.canli_acik:
                self.ekle("[TEMA] ", "tema")
                self.ekle("%s seçildi\n" % self.tema["ad"], "normal")
        elif e.char in ("r", "R"):
            self.ejderha.sifirla()
            if self.canli_acik:
                self.ekle("[SİSTEM] ", "uyari")
                self.ekle("Ejderha sıfırlandı\n", "normal")

    def ates_yagmuru(self):
        for i in range(0, OMURGA, 2):
            x, y = self.ejderha.p[i]
            for _ in range(6):
                a = random.uniform(0, 2 * math.pi)
                v = random.uniform(1, 5)
                self.parcacik(x, y, math.cos(a) * v, math.sin(a) * v - 1, random.randint(30, 60),
                              random.uniform(2, 4.5), "alev")
        if self.canli_acik:
            self.ekle("[ATEŞ] ", "ates")
            self.ekle("Ateş yağmuru!\n", "normal")

    # --------------------------- parcaciklar ---------------------------
    def parcacik(self, x, y, vx, vy, omur, r, tur, renk=None):
        if not self.bos:
            return
        oge = self.bos.pop()
        self.cv.itemconfig(oge, state=tk.NORMAL)
        self.parcaciklar.append({"id": oge, "x": x, "y": y, "vx": vx, "vy": vy, "omur": omur,
                                 "toplam": omur, "r": r, "tur": tur, "renk": renk or "#ffffff"})

    def parcaciklari_isle(self):
        canli = []
        for p in self.parcaciklar:
            p["omur"] -= 1
            if p["omur"] <= 0:
                self.cv.itemconfig(p["id"], state=tk.HIDDEN)
                self.bos.append(p["id"])
                continue
            p["x"] += p["vx"]
            p["y"] += p["vy"]
            p["vx"] *= 0.985
            p["vy"] *= 0.985
            f = 1 - p["omur"] / p["toplam"]
            if p["tur"] == "alev":
                p["vy"] -= 0.045
                renk = alev_renk(self.tema["alev"], f)
                r = p["r"] * (1.0 - 0.55 * f)
            elif p["tur"] == "kul":
                renk = karistir(p["renk"], ARKA, 0.15 + 0.85 * f)
                r = p["r"]
            else:
                renk = karistir(p["renk"], ARKA, f ** 1.4)
                r = p["r"] * (1 - 0.5 * f)
            self.cv.coords(p["id"], p["x"] - r, p["y"] - r, p["x"] + r, p["y"] + r)
            self.cv.itemconfig(p["id"], fill=renk)
            canli.append(p)
        self.parcaciklar = canli

    # ------------------------------ dongu ------------------------------
    def guncelle(self):
        self.kare += 1
        t = time.perf_counter() - self.t0

        # hedef: fare (durursan ejderha dans eder)
        bosta = max(0.0, min(1.0, (t - self.son_hareket - 0.6) / 1.2))
        hx = self.fare[0] + math.cos(t * 2.7) * (150 * bosta + 8)
        hy = self.fare[1] + math.sin(t * 3.6) * (90 * bosta + 6)
        self.ejderha.hareket((hx, hy))
        self.ejderha.ciz(self.tema, t)

        # ates
        ej = self.ejderha
        if self.ates:
            mx, my = ej.agiz
            fx, fy = ej.yon
            for _ in range(7):
                sap = random.uniform(-0.28, 0.28)
                c, s = math.cos(sap), math.sin(sap)
                vx, vy = fx * c - fy * s, fx * s + fy * c
                v = random.uniform(5.5, 10.5)
                self.parcacik(mx, my, vx * v, vy * v, random.randint(24, 46),
                              random.uniform(3.0, 7.0), "alev")

        # govdeden ve kanat uclarindan isilti
        if ej.hiz > 5 and random.random() < 0.8:
            x, y = ej.p[random.randint(2, OMURGA - 4)]
            self.parcacik(x, y, random.uniform(-0.6, 0.6), random.uniform(-0.8, 0.4), random.randint(24, 50),
                          random.uniform(1.2, 2.6), "kivilcim", random.choice(self.tema["parilti"]))
        if random.random() < 0.35:
            uclar = ej.kanat_uclari()
            if uclar:
                x, y = random.choice(uclar)
                self.parcacik(x, y, random.uniform(-0.5, 0.5), random.uniform(-0.6, 0.3), random.randint(22, 44),
                              random.uniform(1.0, 2.2), "kivilcim", random.choice(self.tema["parilti"]))
        # yukselen kor
        if random.random() < 0.25:
            self.parcacik(random.uniform(0, GENISLIK), TUVAL_YUKSEKLIK + 5, random.uniform(-0.3, 0.3),
                          random.uniform(-1.4, -0.5), random.randint(120, 220), random.uniform(0.8, 2.0),
                          "kul", self.tema["alev"][2])
        self.parcaciklari_isle()

        # imlec (isaretci)
        fx, fy = self.fare
        r = 13 + 2.5 * math.sin(t * 6)
        hale = tema_renk(self.tema, "hale", t, 0.0)
        self.cv.coords(self.isaretci[0], fx - r, fy - r, fx + r, fy + r)
        self.cv.coords(self.isaretci[1], fx - 2.5, fy - 2.5, fx + 2.5, fy + 2.5)
        self.cv.itemconfig(self.isaretci[0], outline=hale)
        self.cv.itemconfig(self.isaretci[1], fill=karistir(hale, "#ffffff", 0.6))

        # yildizlar
        n = len(self.yildizlar)
        for j in range(16):
            oge, faz, hiz = self.yildizlar[(self.kare * 16 + j) % n]
            p = (math.sin(t * hiz + faz) + 1) / 2
            self.cv.itemconfig(oge, fill=karistir("#1a1a38", "#e6ebff", p ** 2.2))

        # fps + terminal canli satir
        self.fps_sayac += 1
        simdi = time.perf_counter()
        if simdi - self.fps_zaman >= 1.0:
            self.fps = self.fps_sayac
            self.fps_sayac = 0
            self.fps_zaman = simdi
        if self.kare % 6 == 0:
            self.canli_yaz("> fare=(%4d,%4d)  hız=%5.1f  fps=%2d  alev=%s  parçacık=%3d  tema=%s" % (
                fx, fy, ej.hiz, self.fps, "AÇIK " if self.ates else "KAPALI",
                len(self.parcaciklar), self.tema["ad"]))

    def dongu(self):
        self.guncelle()
        self.kok.after(16, self.dongu)


if __name__ == "__main__":
    pencere = tk.Tk()
    Sahne(pencere)
    pencere.mainloop()