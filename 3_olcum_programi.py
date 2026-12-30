# Ölçüm programı: aynı soruları yapay zekâ kullanmadan, sesin perdesini ölçerek cevaplar.
# Dinletilen sesin notalarına bakmaz, yalnızca ses dosyasını okur.
# Makam testinde, ölçtüğü perdeleri aynı makamdaki başka şarkıların notalarıyla karşılaştırır.

import csv
import os

import numpy as np
import soundfile as sf

from symbtr import SYMBTR_KLASORU, notalari_oku

KOMA = 1200 / 53         # bir koma kaç sent
SINIR = KOMA / 8         # iki nota arasındaki fark bundan azsa "aynı" denir


def frekans_olc(ses, hiz):
    """Ses parçasında en güçlü titreşimin frekansını bulur (Fourier dönüşümü)."""
    pencere = ses * np.hanning(len(ses))
    guc = np.abs(np.fft.rfft(pencere, 65536))
    frekanslar = np.fft.rfftfreq(65536, 1 / hiz)
    guc[frekanslar < 100] = 0                     # seslerimizde 100 Hz'den pes nota yok
    return frekanslar[np.argmax(guc)]


def notalari_karsilastir(ses, hiz):
    """İki nota arasındaki fark (sent). Artı ise ikinci nota daha tizdir."""
    orta = len(ses) // 2                          # birinci nota ilk yarıda, ikinci nota ikinci yarıda
    frekans1 = frekans_olc(ses[:orta], hiz)
    frekans2 = frekans_olc(ses[orta:], hiz)
    return 1200 * np.log2(frekans2 / frekans1)


def ezgideki_perdeler(ses, hiz):
    """Ezgiyi kısa parçalara böler ve oktavın 53 perdesinden her birinin ne kadar duyulduğunu sayar."""
    sayim = np.zeros(53)
    uzunluk = int(0.06 * hiz)
    for bas in range(0, len(ses) - uzunluk, int(0.01 * hiz)):
        parca = ses[bas:bas + uzunluk]
        if np.sqrt(np.mean(parca ** 2)) < 0.001:
            continue                              # sus
        koma = round(53 * np.log2(frekans_olc(parca, hiz) / 440))
        sayim[koma % 53] += 1
    return sayim


def makamdaki_perdeler(makam, haric):
    """Aynı makamdaki bütün şarkıların notalarında hangi perdenin ne kadar kullanıldığı. Dinletilen eser hariç."""
    toplam = np.zeros(53)
    for dosya in sarkilar:
        if not dosya.startswith(makam + "--sarki--") or dosya == haric:
            continue
        sayim = np.zeros(53)
        for koma, saniye in eserler[dosya]:
            if koma is not None:
                sayim[(koma - 305) % 53] += saniye
        toplam += sayim / sayim.sum()
    return toplam


def benzerlik(a, b):
    """İki sayım birbirine ne kadar benziyor? 1 aynı, 0 hiç benzemiyor."""
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))


# SymbTr'deki şarkıların notalarını oku (makamların perdelerini öğrenmek için)
MAKAM_KODU = {"Uşşak": "ussak", "Bûselik": "buselik", "Rast": "rast", "Mâhur": "mahur"}
sarkilar = []
for dosya in sorted(os.listdir(SYMBTR_KLASORU)):
    makam, tur = dosya.split("--")[:2]            # dosya adı: makam--tür--usul--eser--besteci.txt
    if makam in MAKAM_KODU.values() and tur == "sarki":
        sarkilar.append(dosya)
eserler = {dosya: notalari_oku(dosya) for dosya in sarkilar}

with open("eserler.csv", encoding="utf-8-sig") as dosya:
    dinletilen_eser = {satir["ses"]: satir["dosya"] for satir in csv.DictReader(dosya)}

with open("ses_listesi.csv", encoding="utf-8-sig") as dosya:
    sesler = list(csv.DictReader(dosya))

sonuclar = []
for satir in sesler:
    ses, hiz = sf.read(f"sesler/{satir['ses']}.wav")

    if satir["tur"] == "iki_nota":
        fark = notalari_karsilastir(ses, hiz)
        dogru = "aynı" if satir["grup"] == "fark_yok" else "farklı"
        cevap = "farklı" if abs(fark) > SINIR else "aynı"
        sonuclar.append([satir["ses"], "ayni_mi_farkli_mi", satir["grup"], dogru, cevap])
        if satir["grup"] != "fark_yok":
            cevap = "ikinci" if fark > 0 else "birinci"
            sonuclar.append([satir["ses"], "hangisi_tiz", satir["grup"], satir["dogru"], cevap])
    else:
        perdeler = ezgideki_perdeler(ses, hiz)
        puanlar = {}
        for makam in satir["grup"].split("-"):
            ornek = makamdaki_perdeler(MAKAM_KODU[makam], haric=dinletilen_eser[satir["ses"]])
            puanlar[makam] = benzerlik(perdeler, ornek)
        cevap = max(puanlar, key=puanlar.get)
        sonuclar.append([satir["ses"], "hangi_makam", satir["grup"], satir["dogru"], cevap])

# Modellere her soru iki biçimde soruldu. Programın cevabı sorunun biçimine bağlı değildir,
# sayılar karşılaştırılabilsin diye her cevap iki kez yazılır.
with open("cevaplar/olcum_programi.csv", "w", encoding="utf-8-sig", newline="") as dosya:
    yazici = csv.writer(dosya)
    yazici.writerow(["ses", "test", "grup", "bicim", "dogru", "cevap"])
    for ses, test, grup, dogru, cevap in sonuclar:
        for bicim in (1, 2):
            yazici.writerow([ses, test, grup, bicim, dogru, cevap])

print("Ölçüm bitti, cevaplar/olcum_programi.csv yazıldı.")
