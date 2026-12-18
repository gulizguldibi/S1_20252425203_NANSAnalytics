import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog

from modeller import Kategori, Urun, DogrulamaHatasi
from gui.urun_formu import UrunFormu
from gui.yardimci import para, tablo_olustur, tabloyu_doldur, secili_id

SUTUNLAR = [("id", "No", 45), ("ad", "Urun", 190), ("kategori", "Kategori", 120),
            ("alis", "Alis", 100), ("satis", "Satis", 100), ("marj", "Kar Marji", 85),
            ("stok", "Stok", 65)]


class UrunSekmesi(ttk.Frame):

    def __init__(self, ust, veritabani):
        super().__init__(ust, padding=10)
        self.vt = veritabani
        self.urunler = {}
        self._arayuzu_kur()
        self.yenile()

    def _arayuzu_kur(self):
        ust_cubuk = ttk.Frame(self)
        ust_cubuk.pack(fill=tk.X, pady=(0, 8))

        ttk.Label(ust_cubuk, text="Ara:").pack(side=tk.LEFT)
        self.arama = tk.StringVar()
        self.arama.trace_add("write", lambda *_: self.yenile())
        ttk.Entry(ust_cubuk, textvariable=self.arama, width=25).pack(side=tk.LEFT, padx=5)

        for metin, komut in [("Yeni Kategori", self._kategori_ekle), ("Sil", self._sil),
                             ("Duzenle", self._duzenle), ("Yeni Urun", self._ekle)]:
            ttk.Button(ust_cubuk, text=metin, command=komut).pack(side=tk.RIGHT, padx=3)

        cerceve, self.tablo = tablo_olustur(self, SUTUNLAR, yukseklik=18)
        cerceve.pack(fill=tk.BOTH, expand=True)
        self.tablo.tag_configure("kritik", foreground="#c0392b")
        self.tablo.bind("<Double-1>", lambda _: self._duzenle())

        self.bilgi = ttk.Label(self, text="")
        self.bilgi.pack(anchor=tk.W, pady=(6, 0))

    def yenile(self):
        liste = self.vt.urunleri_getir(self.arama.get().strip())
        self.urunler = {u.id: u for u in liste}
        tabloyu_doldur(self.tablo, [
            (u.id, u.ad, u.kategori_adi, para(u.alis_fiyati), para(u.satis_fiyati),
             f"%{u.kar_marji:.1f}", u.stok) for u in liste])
        kritik = 0
        for u in liste:
            if u.kritik_mi():
                self.tablo.item(str(u.id), tags=("kritik",))
                kritik += 1
        self.bilgi.config(text=f"{len(liste)} urun listelendi  |  Kritik stokta "
                               f"(<{Urun.KRITIK_STOK}): {kritik} urun (kirmizi)")

    def _secili_urun(self):
        urun_id = secili_id(self.tablo)
        if urun_id is None:
            messagebox.showinfo("Secim yok", "Lutfen tablodan bir urun secin.")
            return None
        return self.urunler[urun_id]

    def _ekle(self):
        UrunFormu(self, self.vt, self.yenile)

    def _duzenle(self):
        urun = self._secili_urun()
        if urun:
            UrunFormu(self, self.vt, self.yenile, urun)

    def _sil(self):
        urun = self._secili_urun()
        if not urun:
            return
        if not messagebox.askyesno("Silme onayi", f"'{urun.ad}' silinsin mi?"):
            return
        try:
            sonuc = self.vt.urun_sil(urun.id)
        except sqlite3.Error as hata:
            messagebox.showerror("Veri tabani hatasi", str(hata))
            return
        if sonuc == "pasif":
            messagebox.showinfo("Bilgi", "Bu urunun gecmis satislari oldugu icin "
                                         "silinmedi, pasife alindi (listede gorunmez).")
        self.yenile()

    def _kategori_ekle(self):
        ad = simpledialog.askstring("Yeni Kategori", "Kategori adi:", parent=self)
        if ad is None:  # Iptal'e basildi
            return
        try:
            self.vt.kategori_ekle(Kategori(ad))
            messagebox.showinfo("Basarili", f"'{ad.strip()}' kategorisi eklendi.")
        except DogrulamaHatasi as hata:
            messagebox.showwarning("Hatali giris", str(hata))
        except sqlite3.IntegrityError:
            messagebox.showwarning("Hatali giris", "Bu kategori zaten var.")