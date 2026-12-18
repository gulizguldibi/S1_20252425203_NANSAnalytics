import sqlite3
from pathlib import Path


from modeller import Kategori,Urun

KLASOR = Path(__file__).resolve().parent
DB_DOSYASI = KLASOR / "nans.db"
SQL_DOSYASI = KLASOR / "veritabani.sql"

TABLOLAR = """
CREATE TABLE IF NOT EXISTS kategoriler (
    id  INTEGER PRIMARY KEY AUTOINCREMENT,
    ad  TEXT NOT NULL UNIQUE
);
CREATE TABLE IF NOT EXISTS urunler (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    ad           TEXT    NOT NULL,
    kategori_id  INTEGER NOT NULL,
    alis_fiyati  REAL    NOT NULL CHECK (alis_fiyati >= 0),
    satis_fiyati REAL    NOT NULL CHECK (satis_fiyati >= 0),
    stok         INTEGER NOT NULL DEFAULT 0 CHECK (stok >= 0),
    aktif        INTEGER NOT NULL DEFAULT 1 CHECK (aktif IN (0, 1)),
    FOREIGN KEY (kategori_id) REFERENCES kategoriler(id)
);
CREATE TABLE IF NOT EXISTS satislar (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    tarih        TEXT NOT NULL DEFAULT (date('now')),
    musteri_adi  TEXT,
    toplam_tutar REAL NOT NULL DEFAULT 0 CHECK (toplam_tutar >= 0)
);
CREATE TABLE IF NOT EXISTS satis_kalemleri (
    id                 INTEGER PRIMARY KEY AUTOINCREMENT,
    satis_id           INTEGER NOT NULL,
    urun_id            INTEGER NOT NULL,
    adet               INTEGER NOT NULL CHECK (adet > 0),
    birim_satis_fiyati REAL    NOT NULL CHECK (birim_satis_fiyati >= 0),
    birim_alis_fiyati  REAL    NOT NULL CHECK (birim_alis_fiyati >= 0),
    FOREIGN KEY (satis_id) REFERENCES satislar(id) ON DELETE CASCADE,
    FOREIGN KEY (urun_id)  REFERENCES urunler(id)
);
"""


class VeriTabani:
    def __init__(self,dosya=DB_DOSYASI):
        self._baglanti = sqlite3.connect(dosya)
        self._baglanti.row_factory= sqlite3.Row
        self._baglanti.execute("PRAGMA foreign_keys = ON")
        self._hazirla()

    def _hazirla(self):
        self._baglanti.executescript(TABLOLAR)
        bos_mu = self._getir("SELECT COUNT(*) AS n FROM kategoriler")[0]["n"] == 0
        if bos_mu and SQL_DOSYASI.exists():
            self._baglanti.executescript(SQL_DOSYASI.read_text(encoding="utf-8"))
            self._baglanti.execute("PRAGMA foreign_keys = ON")

    def _getir(self, sql, parametreler=()):
        return self._baglanti.execute(sql, parametreler).fetchall()

    def _calistir(self, sql, parametreler=()):
        with self._baglanti:  # hata olursa otomatik geri alir
            imlec = self._baglanti.execute(sql, parametreler)
        return imlec

    def kapat(self):
        self._baglanti.close()

    def kategorileri_getir(self):
        satirlar = self._getir("SELECT id, ad FROM kategoriler ORDER BY ad")
        return [Kategori(s["ad"], s["id"]) for s in satirlar]

    def kategori_ekle(self, kategori):
        imlec = self._calistir("INSERT INTO kategoriler (ad) VALUES (?)", (kategori.ad,))
        kategori.id = imlec.lastrowid
        return kategori.id

    def urunleri_getir(self, arama=""):
        satirlar = self._getir(
            """SELECT u.id, u.ad, u.kategori_id, k.ad AS kategori,
                      u.alis_fiyati, u.satis_fiyati, u.stok
               FROM urunler u JOIN kategoriler k ON k.id = u.kategori_id
               WHERE u.aktif = 1 AND u.ad LIKE ?
               ORDER BY u.ad""",
            (f"%{arama}%",))
        return [Urun(s["ad"], s["kategori_id"], s["alis_fiyati"], s["satis_fiyati"],
                     s["stok"], s["id"], s["kategori"]) for s in satirlar]

    def urun_ekle(self, urun):
        imlec = self._calistir(
            """INSERT INTO urunler (ad, kategori_id, alis_fiyati, satis_fiyati, stok)
               VALUES (?, ?, ?, ?, ?)""",
            (urun.ad, urun.kategori_id, urun.alis_fiyati, urun.satis_fiyati, urun.stok))
        urun.id = imlec.lastrowid
        return urun.id

    def urun_guncelle(self, urun):
        self._calistir(
            """UPDATE urunler SET ad = ?, kategori_id = ?, alis_fiyati = ?,
                      satis_fiyati = ?, stok = ? WHERE id = ?""",
            (urun.ad, urun.kategori_id, urun.alis_fiyati, urun.satis_fiyati,
             urun.stok, urun.id))

    def urun_sil(self, urun_id):
        """Satisi olan urun silinmez, pasife alinir (gecmis raporlar bozulmasin)."""
        satildi_mi = self._getir(
            "SELECT 1 FROM satis_kalemleri WHERE urun_id = ? LIMIT 1", (urun_id,))
        if satildi_mi:
            self._calistir("UPDATE urunler SET aktif = 0 WHERE id = ?", (urun_id,))
            return "pasif"
        self._calistir("DELETE FROM urunler WHERE id = ?", (urun_id,))
        return "silindi"

    def satis_kaydet(self, satis):
        """Fis + kalemler + stok dusme tek islemde (transaction) yapilir."""
        with self._baglanti:
            imlec = self._baglanti.execute(
                "INSERT INTO satislar (tarih, musteri_adi, toplam_tutar) VALUES (?, ?, ?)",
                (satis.tarih, satis.musteri_adi, round(satis.toplam_tutar, 2)))
            satis.id = imlec.lastrowid
            for kalem in satis.kalemler:
                self._baglanti.execute(
                    """INSERT INTO satis_kalemleri
                       (satis_id, urun_id, adet, birim_satis_fiyati, birim_alis_fiyati)
                       VALUES (?, ?, ?, ?, ?)""",
                    (satis.id, kalem.urun.id, kalem.adet,
                     kalem.urun.satis_fiyati, kalem.urun.alis_fiyati))
                stok = self._baglanti.execute(
                    "UPDATE urunler SET stok = stok - ? WHERE id = ? AND stok >= ?",
                    (kalem.adet, kalem.urun.id, kalem.adet))
                if stok.rowcount == 0:
                    raise ValueError(f"{kalem.urun.ad} icin stok yetersiz.")
        return satis.id

    def satislari_getir(self):
        return self._getir(
            """SELECT s.id, s.tarih, s.musteri_adi, s.toplam_tutar,
                      ROUND(SUM(sk.adet * (sk.birim_satis_fiyati - sk.birim_alis_fiyati)), 2) AS kar
               FROM satislar s JOIN satis_kalemleri sk ON sk.satis_id = s.id
               GROUP BY s.id
               ORDER BY s.tarih DESC, s.id DESC""")

    def satis_kalemlerini_getir(self, satis_id):
        return self._getir(
            """SELECT u.ad, sk.adet, sk.birim_satis_fiyati,
                      sk.adet * sk.birim_satis_fiyati AS tutar
               FROM satis_kalemleri sk JOIN urunler u ON u.id = sk.urun_id
               WHERE sk.satis_id = ?""",
            (satis_id,))

    def satis_sil(self, satis_id):
        """Satisi siler ve satilan adetleri stoga geri ekler."""
        with self._baglanti:
            self._baglanti.execute(
                """UPDATE urunler SET stok = stok + (
                       SELECT SUM(adet) FROM satis_kalemleri
                       WHERE satis_id = ? AND urun_id = urunler.id)
                   WHERE id IN (SELECT urun_id FROM satis_kalemleri WHERE satis_id = ?)""",
                (satis_id, satis_id))
            self._baglanti.execute("DELETE FROM satislar WHERE id = ?", (satis_id,))

    def aylik_ozet(self):
        return self._getir(
            """SELECT strftime('%Y-%m', s.tarih) AS ay,
                      ROUND(SUM(sk.adet * sk.birim_satis_fiyati), 2) AS ciro,
                      ROUND(SUM(sk.adet * sk.birim_alis_fiyati), 2)  AS maliyet
               FROM satislar s JOIN satis_kalemleri sk ON sk.satis_id = s.id
               GROUP BY ay ORDER BY ay""")

    def urun_satislari(self):
        return self._getir(
            """SELECT u.ad,
                      SUM(sk.adet) AS adet,
                      ROUND(SUM(sk.adet * sk.birim_satis_fiyati), 2) AS ciro,
                      ROUND(SUM(sk.adet * sk.birim_alis_fiyati), 2)  AS maliyet
               FROM satis_kalemleri sk JOIN urunler u ON u.id = sk.urun_id
               GROUP BY u.id""")

    def kategori_cirosu(self):
        return self._getir(
            """SELECT k.ad AS kategori,
                      ROUND(SUM(sk.adet * sk.birim_satis_fiyati), 2) AS ciro
               FROM satis_kalemleri sk
               JOIN urunler u     ON u.id = sk.urun_id
               JOIN kategoriler k ON k.id = u.kategori_id
               GROUP BY k.id ORDER BY ciro DESC""")


