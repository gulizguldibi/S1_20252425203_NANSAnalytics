import sqlite3
from tkinter import messagebox

from veritabani import VeriTabani
from gui.ana_pencere import AnaPencere


def main():
    try:
        vt = VeriTabani()
    except sqlite3.Error as hata:
        messagebox.showerror("Başlatılamadı",f"Veri Tabanına bağlanamadı : {hata}")
        return
    uygulama = AnaPencere(vt)
    uygulama.mainloop()


if __name__=="__main__":
    main()