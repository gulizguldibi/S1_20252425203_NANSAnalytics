class KarlilikAnalizi:
    def __init__(self,veritabani):
        self._vt = veritabani

    @staticmethod
    def marj_hesapla(ciro,kar):
        return round(kar/ciro*100,1) if ciro else 0.0

    def genel_ozet(self):
        aylar = self._vt.aylik_ozet()
        ciro = sum(a["ciro"] for a in aylar)
        maliyet = sum(a["maliyet"] for a in aylar)
        kar = ciro-maliyet
        return {
            "ciro":ciro,
            "maliyet":maliyet,
            "kar":kar,
            "marj":self.marj_hesapla(ciro,kar),
            "satis_sayisi":len(self._vt.satislari_getir()),
        }

    def aylik_veriler(self):
        return [(a["ay"],a["ciro"],round(a["ciro"]-a["maliyet"],2)) for a in self._vt.aylik_ozet()]

    def en_karli_urunler(self,adet=8):
        urunler = []
        for satir in self._vt.urun_satislari():
            kar = round(satir["ciro"]-satir["maliyet"],2)
            urunler.append({
                "ad":satir["ad"],
                "adet":satir["adet"],
                "kar":kar,
                "marj":self.marj_hesapla(satir["ciro"],kar),
            })
        urunler.sort(key=lambda u:u["kar"],reverse=True)
        return urunler[:adet]


    def kategori_paylari(self):
        satirlar = self._vt.kategori_cirosu()
        toplam = sum(s["ciro"] for s in satirlar)
        return [(s["kategori"], s["ciro"], round(s["ciro"] / toplam * 100, 1) if toplam else 0)
                for s in satirlar]


    def stok_durumu(self,adet=8):
        urunler = sorted(self._vt.urunleri_getir(), key=lambda u: u.stok)
        return [(u.ad, u.stok, u.kritik_mi()) for u in urunler[:adet]]

