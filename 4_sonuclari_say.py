# "cevaplar" klasöründeki cevapları sayar ve sonuç tablolarını yazar.

import csv

MODELLER = {
    "Qwen3-Omni": "qwen3_omni",
    "Gemini": "gemini",
    "gpt-audio-mini": "gpt_audio_mini",
    "Ölçüm programı": "olcum_programi",
}

cevaplar = {}
for model, dosya_adi in MODELLER.items():
    with open(f"cevaplar/{dosya_adi}.csv", encoding="utf-8-sig") as dosya:
        cevaplar[model] = list(csv.DictReader(dosya))


def farkli_sayisi(model, fark):
    """Test 1'de model kaç kez "farklı" dedi?"""
    sayi = 0
    for satir in cevaplar[model]:
        if satir["test"] == "ayni_mi_farkli_mi" and satir["grup"] == fark and satir["cevap"] == "farklı":
            sayi += 1
    return sayi


def dogru_sayisi(model, test, grup):
    """Model bu testte kaç soruyu doğru bildi?"""
    sayi = 0
    for satir in cevaplar[model]:
        if satir["test"] == test and satir["grup"] == grup and satir["cevap"] == satir["dogru"]:
            sayi += 1
    return sayi


def satir_yaz(ilk, sayilar):
    print(f"{ilk:<18}" + "".join(f"{str(sayi):>17}" for sayi in sayilar))


print("Test 1: İki nota aynı mı, farklı mı?  (80 soruda kaç kez 'farklı' dedi)")
satir_yaz("Fark", MODELLER)
for ad, fark in [("Oktav", "oktav"), ("Yarım ses", "yarim_ses"), ("2 koma", "2_koma"),
                 ("1 koma", "1_koma"), ("Fark yok", "fark_yok")]:
    satir_yaz(ad, [farkli_sayisi(model, fark) for model in MODELLER])

# gpt-audio-mini aşağıdaki iki tabloda yok: Test 2'deki cevapları sese bağlı görünmüyordu,
# makam soruları da bu denemede ona sorulmadı.
DIGERLERI = ["Qwen3-Omni", "Gemini", "Ölçüm programı"]

print("\nTest 2: Hangi nota daha tiz?  (80 soruda kaç doğru, tahminle yaklaşık 40)")
satir_yaz("Fark", DIGERLERI)
for ad, fark in [("Oktav", "oktav"), ("Yarım ses", "yarim_ses"), ("1 koma", "1_koma")]:
    satir_yaz(ad, [dogru_sayisi(model, "hangisi_tiz", fark) for model in DIGERLERI])

print("\nTest 3: Hangi makam?  (40 soruda kaç doğru, tahminle yaklaşık 20)")
satir_yaz("", ["Uşşak-Bûselik", "Rast-Mâhur"])
for model in DIGERLERI:
    satir_yaz(model, [dogru_sayisi(model, "hangi_makam", cift) for cift in ["Uşşak-Bûselik", "Rast-Mâhur"]])
