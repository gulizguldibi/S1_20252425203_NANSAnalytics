import tkinter as tk
from tkinter import ttk

def para(tutar):
    metin = f"{tutar:,.2f}"
    metin = metin.replace(",", "X").replace(".", ",").replace("X", ".")
    return f"{metin} TL"


def tablo_olustur(ust, sutunlar, yukseklik=12):
    cerceve = ttk.Frame(ust)
    tablo = ttk.Treeview(cerceve, columns=[s[0] for s in sutunlar],
                         show="headings", height=yukseklik, selectmode="browse")
    for anahtar, baslik, genislik in sutunlar:
        tablo.heading(anahtar, text=baslik)
        tablo.column(anahtar, width=genislik, anchor=tk.W)
    kaydirma = ttk.Scrollbar(cerceve, orient=tk.VERTICAL, command=tablo.yview)
    tablo.configure(yscrollcommand=kaydirma.set)
    tablo.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
    kaydirma.pack(side=tk.RIGHT, fill=tk.Y)
    return cerceve, tablo


def tabloyu_doldur(tablo, satirlar):
    tablo.delete(*tablo.get_children())
    for satir in satirlar:
        tablo.insert("", tk.END, iid=str(satir[0]), values=satir)




def secili_id(tablo):
    secim = tablo.selection()
    return int(secim[0]) if secim else None