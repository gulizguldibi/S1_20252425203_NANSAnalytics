from datetime import date

class DogrulamaHatasi(ValueError):
    pass

class Kayit:
    def __init__(self,kayit_id=None):
        self._id=kayit_id

    @property
    def id(self):
        return self._id

    @id.setter
    def id(self,deger):
        if deger is not None and int(deger)<=0:
            raise DogrulamaHatasi("Geçersiz kayıt numarası!")
        self._id = deger

    def dogrula(self):
        raise NotImplementedError("dogrula() alt sınıfta yazılmalı!")

    @staticmethod
    def metin_kontrol(deger,alan_adi):
        metin = str(deger).strip()
        if not metin:
            raise DogrulamaHatasi(f"{alan_adi} boş bırakılamaz!")
        return metin

    @staticmethod
    def sayi_kontrol(deger,alan_adi,tam_sayi=False):
        try:
            if tam_sayi:
                sayi = int(str(deger).strip())
            else:
                sayi = float(str(deger).strip().replace(",","."))
        except ValueError:
            tur = "tam sayı" if tam_sayi else "sayı"
            raise DogrulamaHatasi(f"{alan_adi} bir {tur} olmalıdır!")
        if sayi<0:
            raise DogrulamaHatasi(f"{alan_adi} negatif olamaz!")
        return sayi



class Kategori(Kayit):

    def __init__(self,ad,kayit_id=None):
        super().__init__(kayit_id)
        self.ad = ad

    @property
    def ad(self):
        return self._ad

    @ad.setter
    def ad(self,deger):
        self._ad = self.metin_kontrol(deger,"Kategori adı")

    def dogrula(self):
        return True

    def __str__(self):
        return self.ad




class Urun(Kayit):
    KRITIK_STOK = 20

    def __init__(self,ad,kategori_id,alis_fiyati,satis_fiyati,stok=0,kayit_id=None,kategori_adi=""):
        super().__init__(kayit_id)
        self.ad = ad
        self.kategori_id = kategori_id
        self.alis_fiyati = alis_fiyati
        self.satis_fiyati = satis_fiyati
        self.stok = stok
        self.kategori_adi = kategori_adi

    @property
    def ad(self):
        return self._ad

    @ad.setter
    def ad(self,deger):
        self._ad = self.metin_kontrol(deger,"Ürün Adı")

    @property
    def kategori_id(self):
        return self._kategori_id
    @kategori_id.setter
    def kategori_id(self,deger):
        if deger is None:
            raise DogrulamaHatasi("Lütfen bir kategori seçiniz!")
        self._kategori_id = int(deger)

    @property
    def alis_fiyati(self):
        return self._alis_fiyati
    @alis_fiyati.setter
    def alis_fiyati(self,deger):
        self._alis_fiyati = self.sayi_kontrol(deger,"Alış Fiyatı")

    @property
    def satis_fiyati(self):
        return self._satis_fiyati
    @satis_fiyati.setter
    def satis_fiyati(self,deger):
        self._satis_fiyati = self.sayi_kontrol(deger,"Satış Fiyatı")

    @property
    def stok(self):
        return self._stok
    @stok.setter
    def stok(self,deger):
        self._stok = self.sayi_kontrol(deger,"Stok",tam_sayi=True)


    @property
    def birim_kar(self):
        return self.satis_fiyati-self.alis_fiyati

    @property
    def kar_marji(self):
        if self.satis_fiyati==0:
            return 0.0
        return self.birim_kar/self.satis_fiyati*100

    def kritik_mi(self):
        return self.stok<self.KRITIK_STOK

    def dogrula(self):
        if self.satis_fiyati<self.alis_fiyati:
            raise DogrulamaHatasi("Satış fiyatı alış fiyatından küçük olamaz!")
        return True

    def __str__(self):
        return f"{self.ad} (Stok : {self.stok})"




class SatisKalemi:
    def __init__(self,urun,adet):
        self.urun = urun
        self.adet = adet

    @property
    def adet(self):
        return self._adet

    @adet.setter
    def adet(self,deger):
        adet = Kayit.sayi_kontrol(deger,"Adet",tam_sayi=True)
        if adet==0:
            raise DogrulamaHatasi("Adet en az 1 olmalıdır!")

        self._adet = adet


    @property
    def tutar(self):
        return self.adet*self.urun.satis_fiyati

    @property
    def maliyet(self):
        return self.adet*self.urun.alis_fiyati

    @property
    def kar(self):
        return self.tutar-self.maliyet






class Satis(Kayit):
    def __init__(self,musteri_adi="",tarih=None,kayit_id=None):
        super().__init__(kayit_id)
        self.musteri_adi = musteri_adi
        self.tarih = tarih or date.today().isoformat()
        self._kalemler = []

    @property
    def tarih(self):
        return self._tarih

    @tarih.setter
    def tarih(self,deger):
        try:
            date.fromisoformat(str(deger).strip())
        except ValueError:
            raise DogrulamaHatasi("Tarihi YYYY-AA-GG şeklinde giriniz !")
        self._tarih = str(deger).strip()

    @property
    def musteri_adi(self):
        return self._musteri_adi
    @musteri_adi.setter
    def musteri_adi(self,deger):
        self._musteri_adi = str(deger).strip()

    @property
    def kalemler(self):
        return list(self._kalemler)

    def kalem_ekle(self,urun,adet):
        yeni = SatisKalemi(urun,adet)
        sepetteki = sum(k.adet for k in self._kalemler if k.urun.id==urun.id)
        if sepetteki+yeni.adet>urun.stok:
            raise DogrulamaHatasi(f"Yetersiz stok hatası : {urun.ad} ürünü için en fazla {urun.stok-sepetteki} adet eklenebilir!")
        for kalem in self._kalemler:
            if kalem.urun.id ==urun.id:
                kalem.adet+=yeni.adet
                return
        self._kalemler.append(yeni)


    def kalem_cikar(self,sira):
        if 0<=sira<len(self._kalemler):
            self._kalemler.pop(sira)


    @property
    def toplam_tutar(self):
        return sum(k.tutar for k in self._kalemler)

    @property
    def toplam_kar(self):
        return sum(k.kar for k in self._kalemler)

    def dogrula(self):
        if not self._kalemler:
            raise DogrulamaHatasi("Sepet boş.Öncelikle ürün eklemeniz gerekmektedir!")
        return True


