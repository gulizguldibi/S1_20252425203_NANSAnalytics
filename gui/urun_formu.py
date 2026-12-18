import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox
from modeller import Urun, DogrulamaHatasi

class UrunFormu(tk.Toplevel):
    def __init__(self, ust, veritabani, kaydedilince, urun=None):
        super().__init__(ust)
        self.vt = veritabani
        self.kaydedilince = kaydedilince  # kayittan sonra cagrilacak fonksiyon
        self.urun = urun
        self.kategoriler = self.vt.kategorileri_getir()

        self.title("Urun Duzenle" if urun else "Yeni Urun")
        self.resizable(False, False)
        self.transient(ust)
        self.grab_set()
        self._arayuzu_kur()
        if urun:
            self._formu_doldur()

    def _arayuzu_kur(self):
        govde = ttk.Frame(self, padding=15)
        govde.pack(fill=tk.BOTH, expand=True)

        self.giris_ad = ttk.Entry(govde, width=30)
        self.secim_kategori = ttk.Combobox(govde, state="readonly", width=28,
                                           values=[k.ad for k in self.kategoriler])
        self.giris_alis = ttk.Entry(govde, width=30)
        self.giris_satis = ttk.Entry(govde, width=30)
        self.giris_stok = ttk.Entry(govde, width=30)

        alanlar = [("Urun adi", self.giris_ad), ("Kategori", self.secim_kategori),
                   ("Alis fiyati (TL)", self.giris_alis),
                   ("Satis fiyati (TL)", self.giris_satis), ("Stok", self.giris_stok)]
        for satir, (etiket, alan) in enumerate(alanlar):
            ttk.Label(govde, text=etiket).grid(row=satir, column=0, sticky=tk.W, pady=4)
            alan.grid(row=satir, column=1, pady=4, padx=(10, 0))

        dugmeler = ttk.Frame(govde)
        dugmeler.grid(row=len(alanlar), column=0, columnspan=2, pady=(12, 0))
        ttk.Button(dugmeler, text="Kaydet", command=self._kaydet).pack(side=tk.LEFT, padx=5)
        ttk.Button(dugmeler, text="Iptal", command=self.destroy).pack(side=tk.LEFT, padx=5)
        self.giris_ad.focus()

    def _formu_doldur(self):
        self.giris_ad.insert(0, self.urun.ad)
        self.secim_kategori.set(self.urun.kategori_adi)
        self.giris_alis.insert(0, f"{self.urun.alis_fiyati:.2f}")
        self.giris_satis.insert(0, f"{self.urun.satis_fiyati:.2f}")
        self.giris_stok.insert(0, str(self.urun.stok))

    def _secili_kategori_id(self):
        sira = self.secim_kategori.current()  # secim yoksa -1
        return self.kategoriler[sira].id if sira >= 0 else None

    def _kaydet(self):
        try:
            yeni = Urun(self.giris_ad.get(), self._secili_kategori_id(),
                        self.giris_alis.get(), self.giris_satis.get(),
                        self.giris_stok.get(),
                        kayit_id=self.urun.id if self.urun else None)
            yeni.dogrula()
            if self.urun:
                self.vt.urun_guncelle(yeni)
            else:
                self.vt.urun_ekle(yeni)
        except DogrulamaHatasi as hata:
            messagebox.showwarning("Hatali giris", str(hata), parent=self)
            return
        except sqlite3.Error as hata:
            messagebox.showerror("Veri tabani hatasi", str(hata), parent=self)
            return
        self.kaydedilince()
        self.destroy()