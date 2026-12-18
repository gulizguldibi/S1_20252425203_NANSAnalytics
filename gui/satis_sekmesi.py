import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox

from modeller import Satis, DogrulamaHatasi
from gui.yardimci import para, tablo_olustur, tabloyu_doldur, secili_id

SEPET_SUTUNLARI = [("sira", "#", 30), ("urun", "Urun", 170), ("adet", "Adet", 50),
                   ("fiyat", "Birim", 95), ("tutar", "Tutar", 100)]
GECMIS_SUTUNLARI = [("id", "Fis", 40), ("tarih", "Tarih", 90), ("musteri", "Musteri", 130),
                    ("tutar", "Tutar", 105), ("kar", "Kar", 95)]
DETAY_SUTUNLARI = [("sira", "#", 30), ("urun", "Urun", 180), ("adet", "Adet", 50),
                   ("fiyat", "Birim", 100), ("tutar", "Tutar", 100)]


class SatisSekmesi(ttk.Frame):

    def __init__(self, ust, veritabani):
        super().__init__(ust, padding=10)
        self.vt = veritabani
        self.urunler = []
        self.satis = Satis()
        self._arayuzu_kur()
        self.yenile()

    def _arayuzu_kur(self):
        sol = ttk.LabelFrame(self, text="Yeni Satis", padding=10)
        sol.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
        sag = ttk.LabelFrame(self, text="Satis Gecmisi", padding=10)
        sag.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(5, 0))
        form = ttk.Frame(sol)
        form.pack(fill=tk.X)
        self.giris_musteri = ttk.Entry(form, width=28)
        self.giris_tarih = ttk.Entry(form, width=28)
        self.secim_urun = ttk.Combobox(form, state="readonly", width=26)
        self.giris_adet = ttk.Spinbox(form, from_=1, to=999, width=8)
        self.giris_adet.set(1)
        for satir, (etiket, alan) in enumerate([("Musteri", self.giris_musteri),
                                                ("Tarih", self.giris_tarih),
                                                ("Urun", self.secim_urun),
                                                ("Adet", self.giris_adet)]):
            ttk.Label(form, text=etiket).grid(row=satir, column=0, sticky=tk.W, pady=3)
            alan.grid(row=satir, column=1, sticky=tk.W, pady=3, padx=(8, 0))
        ttk.Button(form, text="Sepete Ekle", command=self._sepete_ekle).grid(
            row=3, column=1, sticky=tk.E)

        cerceve, self.sepet = tablo_olustur(sol, SEPET_SUTUNLARI, yukseklik=8)
        cerceve.pack(fill=tk.BOTH, expand=True, pady=8)

        alt = ttk.Frame(sol)
        alt.pack(fill=tk.X)
        ttk.Button(alt, text="Seciliyi Cikar", command=self._sepetten_cikar).pack(side=tk.LEFT)
        ttk.Button(alt, text="Satisi Kaydet", command=self._kaydet).pack(side=tk.RIGHT)
        self.etiket_toplam = ttk.Label(alt, text="", font=("Segoe UI", 10, "bold"))
        self.etiket_toplam.pack(side=tk.RIGHT, padx=10)
        cerceve, self.gecmis = tablo_olustur(sag, GECMIS_SUTUNLARI, yukseklik=10)
        cerceve.pack(fill=tk.BOTH, expand=True)
        self.gecmis.bind("<<TreeviewSelect>>", lambda _: self._detay_goster())
        ttk.Button(sag, text="Secili Satisi Sil", command=self._satis_sil).pack(
            anchor=tk.E, pady=6)
        ttk.Label(sag, text="Secili satisin kalemleri:").pack(anchor=tk.W)
        cerceve, self.detay = tablo_olustur(sag, DETAY_SUTUNLARI, yukseklik=5)
        cerceve.pack(fill=tk.BOTH, expand=True)

    def yenile(self):
        """Urun listesini ve satis gecmisini veri tabanindan yeniden okur."""
        self.urunler = [u for u in self.vt.urunleri_getir() if u.stok > 0]
        self.secim_urun["values"] = [str(u) for u in self.urunler]
        self.secim_urun.set("")
        if not self.giris_tarih.get():
            self.giris_tarih.insert(0, self.satis.tarih)
        tabloyu_doldur(self.gecmis, [
            (s["id"], s["tarih"], s["musteri_adi"] or "-", para(s["toplam_tutar"]), para(s["kar"]))
            for s in self.vt.satislari_getir()])
        tabloyu_doldur(self.detay, [])
        self._sepeti_goster()

    def _sepeti_goster(self):
        tabloyu_doldur(self.sepet, [
            (i, k.urun.ad, k.adet, para(k.urun.satis_fiyati), para(k.tutar))
            for i, k in enumerate(self.satis.kalemler, start=1)])
        self.etiket_toplam.config(text=f"Toplam: {para(self.satis.toplam_tutar)}")

    def _sepete_ekle(self):
        sira = self.secim_urun.current()
        if sira < 0:
            messagebox.showinfo("Secim yok", "Lutfen bir urun secin.")
            return
        try:
            self.satis.kalem_ekle(self.urunler[sira], self.giris_adet.get())
        except DogrulamaHatasi as hata:
            messagebox.showwarning("Hatali giris", str(hata))
            return
        self.giris_adet.set(1)
        self._sepeti_goster()

    def _sepetten_cikar(self):
        sira = secili_id(self.sepet)
        if sira is not None:
            self.satis.kalem_cikar(sira - 1)  # tabloda 1'den, listede 0'dan baslar
            self._sepeti_goster()

    def _kaydet(self):
        try:
            self.satis.musteri_adi = self.giris_musteri.get()
            self.satis.tarih = self.giris_tarih.get()
            self.satis.dogrula()
            fis_no = self.vt.satis_kaydet(self.satis)
        except DogrulamaHatasi as hata:
            messagebox.showwarning("Hatali giris", str(hata))
            return
        except (sqlite3.Error, ValueError) as hata:
            messagebox.showerror("Kayit yapilamadi", str(hata))
            return
        messagebox.showinfo("Basarili", f"{fis_no} numarali satis kaydedildi.\n"
                                        f"Tutar: {para(self.satis.toplam_tutar)}  "
                                        f"Kar: {para(self.satis.toplam_kar)}")
        self.satis = Satis()  # yeni, bos sepet
        self.giris_musteri.delete(0, tk.END)
        self.yenile()

    def _detay_goster(self):
        satis_id = secili_id(self.gecmis)
        if satis_id is None:
            return
        tabloyu_doldur(self.detay, [
            (i, k["ad"], k["adet"], para(k["birim_satis_fiyati"]), para(k["tutar"]))
            for i, k in enumerate(self.vt.satis_kalemlerini_getir(satis_id), start=1)])

    def _satis_sil(self):
        satis_id = secili_id(self.gecmis)
        if satis_id is None:
            messagebox.showinfo("Secim yok", "Lutfen silinecek satisi secin.")
            return
        if not messagebox.askyesno("Silme onayi", f"{satis_id} numarali satis silinsin mi?\n"
                                                  "Satilan urunler stoga geri eklenecek."):
            return
        try:
            self.vt.satis_sil(satis_id)
        except sqlite3.Error as hata:
            messagebox.showerror("Veri tabani hatasi", str(hata))
            return
        self.yenile()





