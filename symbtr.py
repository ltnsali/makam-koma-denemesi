# SymbTr nota dosyalarını okur.
# SymbTr'de her eser bir metin dosyasıdır, her satırda bir nota vardır.

import os

SYMBTR_KLASORU = "txt_v3"       # Zenodo'dan indirilen txt_v3.zip'in açılmış hâli


def notalari_oku(dosya_adi):
    """Eserin notalarını (koma, saniye) listesi olarak verir. Suslarda koma yerine None yazar."""
    with open(os.path.join(SYMBTR_KLASORU, dosya_adi), encoding="utf-8", errors="ignore") as dosya:
        satirlar = dosya.read().splitlines()

    basliklar = satirlar[0].split("\t")
    notalar = []
    for satir in satirlar[1:]:
        nota = dict(zip(basliklar, satir.split("\t")))
        if not nota.get("Ms") or float(nota["Ms"]) <= 0:
            continue                       # süresi olmayan satırlar (süsleme, işaret) çalınmaz
        koma = int(float(nota["KomaAE"]))
        saniye = float(nota["Ms"]) / 1000
        if koma < 0:
            notalar.append((None, saniye))
        elif nota["NotaAE"].strip():
            notalar.append((koma, saniye))
    return notalar


def ilk_20_saniye(notalar):
    """Baştaki susları atar, 20 saniye dolana kadar notaları alır."""
    secilen = []
    gecen_sure = 0
    for koma, saniye in notalar:
        if not secilen and koma is None:
            continue
        if gecen_sure >= 20:
            break
        secilen.append((koma, saniye))
        gecen_sure += saniye
    while secilen[-1][0] is None:          # sonda sus kalmasın
        secilen.pop()
    return secilen
