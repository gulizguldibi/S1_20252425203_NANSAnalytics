-- =====================================================================
-- NANS Analytics - Satis ve Karlilik Analiz Sistemi
-- Veri tabani: SQLite
-- Kaynak: NANS ERP veri tabani projesinin (SQL Server) sadelestirilmis hali
-- Not: SQLite'ta yabanci anahtarlar her baglantida acilmalidir:
--      PRAGMA foreign_keys = ON;
-- =====================================================================

PRAGMA foreign_keys = ON;

-- ---------------------------------------------------------------------
-- 1) TABLOLAR
-- ---------------------------------------------------------------------

DROP TABLE IF EXISTS satis_kalemleri;
DROP TABLE IF EXISTS satislar;
DROP TABLE IF EXISTS urunler;
DROP TABLE IF EXISTS kategoriler;

-- Urun kategorileri (eski projedeki Categories)
CREATE TABLE kategoriler (
    id  INTEGER PRIMARY KEY AUTOINCREMENT,
    ad  TEXT    NOT NULL UNIQUE
);

-- Urunler (eski projedeki Products + Inventory birlestirildi)
-- alis_fiyati: karlilik hesabi icin eklendi
-- stok: depo tablosu yerine dogrudan urunde tutuluyor
CREATE TABLE urunler (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    ad           TEXT    NOT NULL,
    kategori_id  INTEGER NOT NULL,
    alis_fiyati  REAL    NOT NULL CHECK (alis_fiyati >= 0),
    satis_fiyati REAL    NOT NULL CHECK (satis_fiyati >= 0),
    stok         INTEGER NOT NULL DEFAULT 0 CHECK (stok >= 0),
    aktif        INTEGER NOT NULL DEFAULT 1 CHECK (aktif IN (0, 1)),
    FOREIGN KEY (kategori_id) REFERENCES kategoriler(id)
);

-- Satis fisleri (eski projedeki Orders)
CREATE TABLE satislar (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    tarih        TEXT    NOT NULL DEFAULT (date('now')),   -- YYYY-MM-DD
    musteri_adi  TEXT,
    toplam_tutar REAL    NOT NULL DEFAULT 0 CHECK (toplam_tutar >= 0)
);

-- Bir satistaki urun satirlari (eski projedeki OrderItems)
-- Fiyatlar satis anindaki degerleriyle saklanir; urunun fiyati
-- sonradan degisse bile gecmis kar hesabi bozulmaz.
CREATE TABLE satis_kalemleri (
    id                 INTEGER PRIMARY KEY AUTOINCREMENT,
    satis_id           INTEGER NOT NULL,
    urun_id            INTEGER NOT NULL,
    adet               INTEGER NOT NULL CHECK (adet > 0),
    birim_satis_fiyati REAL    NOT NULL CHECK (birim_satis_fiyati >= 0),
    birim_alis_fiyati  REAL    NOT NULL CHECK (birim_alis_fiyati >= 0),
    FOREIGN KEY (satis_id) REFERENCES satislar(id) ON DELETE CASCADE,
    FOREIGN KEY (urun_id)  REFERENCES urunler(id)
);

-- ---------------------------------------------------------------------
-- 2) ORNEK VERILER
-- ---------------------------------------------------------------------

INSERT INTO kategoriler (ad) VALUES
    ('Elektronik'),
    ('Giyim'),
    ('Ev ve Yasam'),
    ('Kozmetik');

INSERT INTO urunler (ad, kategori_id, alis_fiyati, satis_fiyati, stok) VALUES
    ('Kablosuz Kulaklik',   1,  450.00,  749.90, 40),
    ('Akilli Saat',         1, 1800.00, 2699.00, 15),
    ('Powerbank 10000mAh',  1,  320.00,  549.90, 60),
    ('Basic Tisort',        2,   90.00,  249.90, 120),
    ('Kot Pantolon',        2,  380.00,  799.90, 45),
    ('Kapusonlu Sweatshirt',2,  260.00,  599.90, 30),
    ('Kahve Kupasi',        3,   45.00,  149.90, 80),
    ('Masa Lambasi',        3,  210.00,  449.90, 25),
    ('Nemlendirici Krem',   4,  110.00,  289.90, 70),
    ('Parfum 50ml',         4,  650.00, 1299.00, 18);

INSERT INTO satislar (id, tarih, musteri_adi, toplam_tutar) VALUES
    (1,  '2026-09-05', 'Ayse Yilmaz',   1499.80),
    (2,  '2026-09-18', 'Mehmet Kaya',   2699.00),
    (3,  '2026-09-27', 'Zeynep Demir',   899.40),
    (4,  '2026-10-03', 'Can Aydin',     1349.80),
    (5,  '2026-10-14', 'Elif Sahin',    1599.80),
    (6,  '2026-10-22', 'Ayse Yilmaz',    689.70),
    (7,  '2026-10-30', 'Burak Celik',   3248.90),
    (8,  '2026-11-04', 'Deniz Arslan',  1099.70),
    (9,  '2026-11-12', 'Mehmet Kaya',   1299.00),
    (10, '2026-11-21', 'Selin Ozturk',  2039.50),
    (11, '2026-11-29', 'Can Aydin',      869.70),
    (12, '2026-12-02', 'Zeynep Demir',  5398.00),
    (13, '2026-12-08', 'Elif Sahin',    1749.60),
    (14, '2026-12-11', 'Burak Celik',    899.70),
    (15, '2026-12-14', 'Selin Ozturk',  2098.90);

INSERT INTO satis_kalemleri (satis_id, urun_id, adet, birim_satis_fiyati, birim_alis_fiyati) VALUES
    (1,  1, 2,  749.90,  450.00),
    (2,  2, 1, 2699.00, 1800.00),
    (3,  7, 6,  149.90,   45.00),
    (4,  6, 1,  599.90,  260.00),
    (4,  1, 1,  749.90,  450.00),
    (5,  5, 2,  799.90,  380.00),
    (6,  4, 1,  249.90,   90.00),
    (6,  7, 1,  149.90,   45.00),
    (6,  9, 1,  289.90,  110.00),
    (7,  2, 1, 2699.00, 1800.00),
    (7,  3, 1,  549.90,  320.00),
    (8,  4, 2,  249.90,   90.00),
    (8,  6, 1,  599.90,  260.00),
    (9, 10, 1, 1299.00,  650.00),
    (10, 8, 2,  449.90,  210.00),
    (10, 4, 1,  249.90,   90.00),
    (10, 6, 1,  599.90,  260.00),
    (10, 9, 1,  289.90,  110.00),
    (11, 9, 3,  289.90,  110.00),
    (12, 2, 2, 2699.00, 1800.00),
    (13, 5, 1,  799.90,  380.00),
    (13, 7, 1,  149.90,   45.00),
    (13, 3, 1,  549.90,  320.00),
    (13, 4, 1,  249.90,   90.00),
    (14, 7, 2,  149.90,   45.00),
    (14, 6, 1,  599.90,  260.00),
    (15,10, 1, 1299.00,  650.00),
    (15, 5, 1,  799.90,  380.00);

-- ---------------------------------------------------------------------
-- 3) UYGULAMANIN KULLANDIGI TEMEL SORGULAR
--    (? isaretleri Python'dan gonderilen parametrelerdir)
-- ---------------------------------------------------------------------

-- 3.1 Urun CRUD
-- Ekle:
--   INSERT INTO urunler (ad, kategori_id, alis_fiyati, satis_fiyati, stok) VALUES (?, ?, ?, ?, ?);
-- Listele (kategori adiyla birlikte):
--   SELECT u.id, u.ad, k.ad AS kategori, u.alis_fiyati, u.satis_fiyati, u.stok
--   FROM urunler u JOIN kategoriler k ON k.id = u.kategori_id
--   WHERE u.aktif = 1 ORDER BY u.ad;
-- Guncelle:
--   UPDATE urunler SET ad = ?, kategori_id = ?, alis_fiyati = ?, satis_fiyati = ?, stok = ? WHERE id = ?;
-- Sil (satisi olan urun silinemez; pasife alinir):
--   UPDATE urunler SET aktif = 0 WHERE id = ?;
--   DELETE FROM urunler WHERE id = ? AND id NOT IN (SELECT urun_id FROM satis_kalemleri);

-- 3.2 Satis kaydi
--   INSERT INTO satislar (tarih, musteri_adi, toplam_tutar) VALUES (?, ?, ?);
--   INSERT INTO satis_kalemleri (satis_id, urun_id, adet, birim_satis_fiyati, birim_alis_fiyati) VALUES (?, ?, ?, ?, ?);
--   UPDATE urunler SET stok = stok - ? WHERE id = ? AND stok >= ?;

-- 3.3 Analiz sorgulari

-- Aylik ciro, maliyet ve kar
SELECT strftime('%Y-%m', s.tarih)                              AS ay,
       ROUND(SUM(sk.adet * sk.birim_satis_fiyati), 2)          AS ciro,
       ROUND(SUM(sk.adet * sk.birim_alis_fiyati), 2)           AS maliyet,
       ROUND(SUM(sk.adet * (sk.birim_satis_fiyati - sk.birim_alis_fiyati)), 2) AS kar
FROM satislar s
JOIN satis_kalemleri sk ON sk.satis_id = s.id
GROUP BY ay
ORDER BY ay;

-- Urun bazinda satis adedi ve kar (en karli urunler)
SELECT u.ad,
       SUM(sk.adet)                                                        AS satilan_adet,
       ROUND(SUM(sk.adet * (sk.birim_satis_fiyati - sk.birim_alis_fiyati)), 2) AS kar
FROM satis_kalemleri sk
JOIN urunler u ON u.id = sk.urun_id
GROUP BY u.id
ORDER BY kar DESC;

-- Kategori bazinda ciro
SELECT k.ad AS kategori,
       ROUND(SUM(sk.adet * sk.birim_satis_fiyati), 2) AS ciro
FROM satis_kalemleri sk
JOIN urunler u     ON u.id = sk.urun_id
JOIN kategoriler k ON k.id = u.kategori_id
GROUP BY k.id
ORDER BY ciro DESC;

-- Kritik stok uyarisi (stogu 20'nin altinda olan urunler)
SELECT ad, stok FROM urunler WHERE aktif = 1 AND stok < 20 ORDER BY stok;
