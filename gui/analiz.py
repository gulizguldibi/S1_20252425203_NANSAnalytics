import tkinter as tk
from tkinter import ttk

from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from analiz import KarlilikAnalizi
from modeller import Urun
from gui.yardimci import para

MAVI, YESIL, KIRMIZI, GRI = "#2a78c4", "#2e9e6b", "#c0392b", "#9aa5b1"

class AnalizSekmesi(ttk.Frame):

    def __init__(self, ust, veritabani):
        super().__init__(ust, padding=10)
        self.analiz = KarlilikAnalizi(veritabani)
        self._arayuzu_kur()
        self.yenile()

    def _arayuzu_kur(self):
        kartlar = ttk.Frame(self)
        kartlar.pack(fill=tk.X)
        self.kart_etiketleri = {}
        for anahtar, baslik in [("ciro", "Toplam Ciro"), ("maliyet", "Toplam Maliyet"),
                                ("kar", "Net Kar"), ("marj", "Kar Marji"),
                                ("satis_sayisi", "Satis Sayisi")]:
            kart = ttk.LabelFrame(kartlar, text=baslik, padding=(10, 4))
            kart.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=4)
            etiket = ttk.Label(kart, text="-", font=("Segoe UI", 13, "bold"))
            etiket.pack()
            self.kart_etiketleri[anahtar] = etiket
        ttk.Button(kartlar, text="Yenile", command=self.yenile).pack(side=tk.LEFT, padx=4)

        # Tek bir Figure icinde 2x2 = 4 grafik
        self.figur = Figure(figsize=(10, 6), dpi=90)
        self.figur.subplots_adjust(hspace=0.45, wspace=0.45, left=0.17, right=0.97)
        self.eksenler = [self.figur.add_subplot(2, 2, i) for i in range(1, 5)]
        self.tuval = FigureCanvasTkAgg(self.figur, master=self)
        self.tuval.get_tk_widget().pack(fill=tk.BOTH, expand=True, pady=(10, 0))

    def yenile(self):
        ozet = self.analiz.genel_ozet()
        self.kart_etiketleri["ciro"].config(text=para(ozet["ciro"]))
        self.kart_etiketleri["maliyet"].config(text=para(ozet["maliyet"]))
        self.kart_etiketleri["kar"].config(text=para(ozet["kar"]))
        self.kart_etiketleri["marj"].config(text=f"%{ozet['marj']}")
        self.kart_etiketleri["satis_sayisi"].config(text=str(ozet["satis_sayisi"]))

        for eksen in self.eksenler:
            eksen.clear()
        self._aylik_grafik(self.eksenler[0])
        self._urun_grafigi(self.eksenler[1])
        self._kategori_grafigi(self.eksenler[2])
        self._stok_grafigi(self.eksenler[3])
        self.tuval.draw()

    def _aylik_grafik(self, eksen):
        veriler = self.analiz.aylik_veriler()
        aylar = [v[0] for v in veriler]
        konum = range(len(aylar))
        eksen.bar([x - 0.2 for x in konum], [v[1] for v in veriler], 0.4, label="Ciro", color=MAVI)
        eksen.bar([x + 0.2 for x in konum], [v[2] for v in veriler], 0.4, label="Kar", color=YESIL)
        eksen.set_xticks(list(konum), aylar)
        eksen.set_title("Aylik Ciro ve Kar (TL)")
        eksen.legend(fontsize=8)

    def _urun_grafigi(self, eksen):
        urunler = self.analiz.en_karli_urunler()[::-1]   # en karli en ustte gorunsun
        eksen.barh([u["ad"] for u in urunler], [u["kar"] for u in urunler], color=YESIL)
        eksen.set_title("En Karli Urunler (TL)")
        eksen.tick_params(axis="y", labelsize=8)

    def _kategori_grafigi(self, eksen):
        paylar = self.analiz.kategori_paylari()
        eksen.pie([p[1] for p in paylar], labels=[p[0] for p in paylar],
                  autopct="%1.0f%%", startangle=90, textprops={"fontsize": 8},
                  colors=[MAVI, YESIL, "#e0a030", "#8e6bbf", GRI][:len(paylar)])
        eksen.set_title("Kategorilere Gore Ciro")

    def _stok_grafigi(self, eksen):
        stoklar = self.analiz.stok_durumu()[::-1]
        renkler = [KIRMIZI if kritik else GRI for _, _, kritik in stoklar]
        eksen.barh([s[0] for s in stoklar], [s[1] for s in stoklar], color=renkler)
        eksen.axvline(Urun.KRITIK_STOK, color=KIRMIZI, linestyle="--", linewidth=1)
        eksen.set_title(f"En Dusuk Stoklar (kirmizi: <{Urun.KRITIK_STOK})")
        eksen.tick_params(axis="y", labelsize=8)