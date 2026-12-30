# Testlerde kullanılan sesleri üretir ve "sesler" klasörüne yazar.
#   Test 1 ve Test 2: art arda iki nota
#   Test 3: SymbTr'deki şarkıların ilk 20 saniyesi
# Hangi seste ne olduğu ses_listesi.csv dosyasına yazılır.

import csv
import os
import random

import numpy as np
import soundfile as sf

from symbtr import ilk_20_saniye, notalari_oku

HIZ = 16000              # bir saniyedeki ses örneği sayısı
KOMA = 1200 / 53         # oktav 1200 sent ve 53 koma, yani bir koma yaklaşık 22,6 sent

# İki nota arasındaki farklar (sent)
FARKLAR = {
    "oktav": 1200,
    "yarim_ses": 100,
    "2_koma": 2 * KOMA,
    "1_koma": KOMA,
    "fark_yok": 0,
}


def tel_sesi(frekans, saniye):
    """Mızrapla çalınan bir tele benzeyen ses üretir."""
    zaman = np.arange(round(saniye * HIZ)) / HIZ
    ses = np.zeros(len(zaman))

    # Bir tel yalnızca kendi frekansında değil, onun 2, 3, 4... katlarında da titreşir.
    # Katlar büyüdükçe ses zayıflar ve daha çabuk söner.
    for kat in range(1, 15):
        if kat * frekans > 0.45 * HIZ:
            break
        sonme = np.exp(-zaman * (1 + 0.35 * (kat - 1)) / 0.55)
        ses += sonme * np.sin(2 * np.pi * kat * frekans * zaman) / kat

    # Notanın başında ve sonunda "çıt" sesi olmasın diye ses yumuşak başlar ve biter.
    bas = int(0.004 * HIZ)
    son = int(0.015 * HIZ)
    ses[:bas] *= np.linspace(0, 1, bas, endpoint=False)
    ses[-son:] *= 0.5 * (1 + np.cos(np.linspace(0, np.pi, son)))
    return ses


def sesi_esitle(ses, en_kisik=0):
    """Bütün sesler aynı yükseklikte olsun. en_kisik'ten kısık yerler (suslar) hesaba katılmaz."""
    duyulan = ses[np.abs(ses) >= en_kisik]
    return ses * 0.1 / np.sqrt(np.mean(duyulan ** 2))


def sessizlik(saniye):
    return np.zeros(int(saniye * HIZ))


def iki_nota(frekans1, frekans2):
    nota1 = sesi_esitle(tel_sesi(frekans1, 0.9))
    nota2 = sesi_esitle(tel_sesi(frekans2, 0.9))
    return np.concatenate([sessizlik(0.1), nota1, sessizlik(0.5), nota2, sessizlik(0.1)])


def ezgi(notalar):
    parcalar = []
    for koma, saniye in notalar:
        if koma is None:
            parcalar.append(np.zeros(round(saniye * HIZ)))
        else:
            frekans = 440 * 2 ** ((koma - 305) / 53)   # SymbTr'de La notası 305. koma, 440 Hz
            parcalar.append(tel_sesi(frekans, saniye))
    return sesi_esitle(np.concatenate(parcalar), en_kisik=0.0001)


os.makedirs("sesler", exist_ok=True)
liste = []

# --- Test 1 ve Test 2: iki nota ---
# 40 orta frekans, 300 ile 600 Hz arasına eşit aralıklarla dağılır.
# Sabit sayı (20261229) sayesinde program her çalıştığında aynı sesler çıkar.
rastgele = random.Random(20261229)
orta_frekanslar = [300 * 2 ** ((i + rastgele.random()) / 40) for i in range(40)]
rastgele.shuffle(orta_frekanslar)

for fark, sent in FARKLAR.items():
    for i, orta in enumerate(orta_frekanslar):
        # Seslerin yarısında birinci, yarısında ikinci nota tizdir.
        # Seçeneklerin soruda hangi sırayla yazılacağı da (0 ya da 1) yarı yarıyadır.
        durum = (i // 4 + i % 4) % 4
        ikinci_tiz = durum < 2
        secenek_sirasi = durum % 2

        pes = orta * 2 ** (-sent / 2 / 1200)
        tiz = orta * 2 ** (sent / 2 / 1200)
        ses = iki_nota(pes, tiz) if ikinci_tiz else iki_nota(tiz, pes)

        ad = f"{fark}_{i:02d}"
        sf.write(f"sesler/{ad}.wav", ses, HIZ)
        if fark == "fark_yok":
            tiz_olan = ""
        else:
            tiz_olan = "ikinci" if ikinci_tiz else "birinci"
        liste.append([ad, "iki_nota", fark, tiz_olan, secenek_sirasi])

# --- Test 3: makam ezgileri ---
# eserler.csv'de her makamdan rastgele seçilmiş 10 şarkı var.
with open("eserler.csv", encoding="utf-8-sig") as dosya:
    for satir in csv.DictReader(dosya):
        notalar = ilk_20_saniye(notalari_oku(satir["dosya"]))
        sf.write(f"sesler/{satir['ses']}.wav", ezgi(notalar), HIZ)
        liste.append([satir["ses"], "ezgi", satir["soru"], satir["makam"], satir["secenek_sirasi"]])

with open("ses_listesi.csv", "w", encoding="utf-8-sig", newline="") as dosya:
    yazici = csv.writer(dosya)
    yazici.writerow(["ses", "tur", "grup", "dogru", "secenek_sirasi"])
    yazici.writerows(liste)

print(len(liste), "ses üretildi.")
