import tkinter as tk
from tkinter import ttk

from gui.urun_sekmesi import UrunSekmesi
from gui.satis_sekmesi import SatisSekmesi
from gui.analiz import AnalizSekmesi


class AnaPencere(tk.Tk):

    def __init__(self, veritabani):
        super().__init__()
        self.vt = veritabani
        self.title("NANS Analytics - Satis ve Karlilik Analiz Sistemi")
        self.geometry("1100x720")
        self.minsize(950, 620)
        ttk.Style(self).theme_use("clam")

        self.defter = ttk.Notebook(self)
        self.defter.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)
        self.sekmeler = [
            (UrunSekmesi(self.defter, self.vt), "  Urunler  "),
            (SatisSekmesi(self.defter, self.vt), "  Satislar  "),
            (AnalizSekmesi(self.defter, self.vt), "  Analiz  "),
        ]
        for sekme, baslik in self.sekmeler:
            self.defter.add(sekme, text=baslik)

        # Sekme degisince o sekmenin verisini tazele (orn. satistan sonra stoklar)
        self.defter.bind("<<NotebookTabChanged>>", self._sekme_degisti)
        self.protocol("WM_DELETE_WINDOW", self._kapat)

    def _sekme_degisti(self, _olay):
        sira = self.defter.index(self.defter.select())
        self.sekmeler[sira][0].yenile()

    def _kapat(self):
        self.vt.kapat()
        self.destroy()