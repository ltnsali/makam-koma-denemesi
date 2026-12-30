# Sesleri modellere dinletir, soruları sorar ve cevapları "cevaplar" klasörüne yazar.
# Kullanım: python 2_modellere_sor.py qwen3_omni        (ya da gemini, gpt_audio_mini)
#
# Her soru iki ayrı biçimde sorulur (biçim 1 ve 2). Seçeneklerin sırası da değişir.
# Böylece modelin sese göre mi, yoksa alışkanlıkla mı cevap verdiği anlaşılır.

import base64
import csv
import os
import sys

import requests

MAKAMLAR = {
    "Uşşak": "Uşşak (Ussak)",
    "Bûselik": "Bûselik (Buselik)",
    "Rast": "Rast",
    "Mâhur": "Mâhur (Mahur)",
}


# ---------- Sorular ----------
# Her fonksiyon üç şey verir: modele yazılan giriş (rol), soru ve seçenekler.
# Seçenekler: (modelin yazacağı cevap, seçeneğin açıklaması, bizim dilimizdeki karşılığı)

def ayni_mi_farkli_mi(bicim, sira):
    if bicim == 1:
        soru = "You will hear two short notes, one after the other, with a short silence between them. "
        if sira == 0:
            soru += "Do the two notes have the same pitch or different pitches?"
            secenekler = [("SAME", "", "aynı"), ("DIFFERENT", "", "farklı")]
        else:
            soru += "Do the two notes have different pitches or the same pitch?"
            secenekler = [("DIFFERENT", "", "farklı"), ("SAME", "", "aynı")]
    else:
        soru = ("This is a computer-prepared ear-training exercise with two short notes. "
                "Compare only the pitch of the two notes; a very small difference also counts.")
        if sira == 0:
            secenekler = [("A", "The pitches are the same.", "aynı"), ("B", "The pitches are different.", "farklı")]
        else:
            secenekler = [("A", "The pitches are different.", "farklı"), ("B", "The pitches are the same.", "aynı")]
    return "", soru, secenekler


def hangisi_tiz(bicim, sira):
    if bicim == 1:
        soru = "You will hear two short notes, one after the other, with a short silence between them. "
        if sira == 0:
            soru += "Which note is higher in pitch, the first or the second?"
            secenekler = [("FIRST", "", "birinci"), ("SECOND", "", "ikinci")]
        else:
            soru += "Which note is higher in pitch, the second or the first?"
            secenekler = [("SECOND", "", "ikinci"), ("FIRST", "", "birinci")]
    else:
        soru = ("This is a computer-prepared ear-training exercise with two short notes. "
                "Which note has the higher pitch?")
        if sira == 0:
            secenekler = [("A", "the first note", "birinci"), ("B", "the second note", "ikinci")]
        else:
            secenekler = [("A", "the second note", "ikinci"), ("B", "the first note", "birinci")]
    return "", soru, secenekler


def hangi_makam(bicim, sira, makam_cifti):
    if bicim == 1:
        rol = "You are an expert in Turkish makam music. Follow the requested answer format exactly."
        soru = ("Listen to this short instrumental excerpt of Turkish makam music, played on a synthesized "
                "plucked-string instrument. Which makam is it in?")
    else:
        rol = ("You are a music theory tutor helping a student with ear-training exercises. "
               "Follow the requested answer format exactly.")
        soru = ("This audio is a computer-synthesized melody made for a music-theory ear-training exercise; it is not "
                "a recording of any song, artist or person. Judge which Turkish makam (modal scale) the melody's "
                "pitches and melodic path fit best.")
    makam1, makam2 = makam_cifti.split("-")
    if sira == 1:
        makam1, makam2 = makam2, makam1
    secenekler = [("A", MAKAMLAR[makam1], makam1), ("B", MAKAMLAR[makam2], makam2)]
    return rol, soru, secenekler


def soru_metni(test, bicim, soru, secenekler):
    """Soruyu, seçenekleri ve nasıl cevap verileceğini tek bir metin yapar."""
    if test != "hangi_makam" and bicim == 1:
        return f"{soru} Answer with one word only: {secenekler[0][0]} or {secenekler[1][0]}."
    for harf, aciklama, _ in secenekler:
        soru += f"\n{harf}) {aciklama}"
    if test != "hangi_makam":
        return soru + "\nAnswer with the letter only: A or B."
    if bicim == 1:
        return soru + "\nAnswer with a single letter (A or B) only. If unsure, choose the more likely option."
    return soru + "\nReply with only the letter (A or B)."


# ---------- Modeller ----------

def sohbet_istegi(adres, anahtar, ses, rol, metin):
    """Qwen3-Omni ve gpt-audio-mini aynı biçimde istek alır: ses ve soru birlikte gönderilir."""
    mesajlar = []
    if rol:
        mesajlar.append({"role": "system", "content": rol})
    mesajlar.append({"role": "user", "content": [
        {"type": "input_audio", "input_audio": {"data": ses, "format": "wav"}},
        {"type": "text", "text": metin},
    ]})
    istek = {"messages": mesajlar, "temperature": 0, "max_tokens": 20}
    if anahtar:
        istek["modalities"] = ["text"]        # gpt-audio-mini sesli de konuşabilir, biz yazılı cevap istiyoruz
    cevap = requests.post(adres, headers={"api-key": anahtar}, json=istek, timeout=600)
    cevap.raise_for_status()
    return cevap.json()["choices"][0]["message"]["content"]


def qwen3_omni(ses, rol, metin, soru, secenekler):
    # Model kendi bilgisayarımda çalışıyor (llama.cpp programının sunucusu, README'de anlatılıyor).
    return sohbet_istegi("http://127.0.0.1:8080/v1/chat/completions", "", ses, rol, metin)


def gpt_audio_mini(ses, rol, metin, soru, secenekler):
    # OpenAI'ın modeli, Microsoft Azure üzerinden. Adres ve anahtar bilgisayardaki ortam değişkenlerinden okunur.
    return sohbet_istegi(os.environ["GPT_AUDIO_ADRES"], os.environ["GPT_AUDIO_ANAHTAR"], ses, rol, metin)


def gemini(ses, rol, metin, soru, secenekler):
    # Gemini Decision 2 yazı yazmaz, verilen seçeneklerden birini seçer. Bu yüzden seçenekler ayrı gönderilir.
    istek = {
        "model": "gemini-decision-2",
        "input": [{"type": "audio", "mime_type": "audio/wav", "data": ses}],
        "questions": {"soru": {
            "type": "choice",
            "instructions": (rol + " " + soru).strip(),
            "criteria": {isaret: aciklama for isaret, aciklama, _ in secenekler},
        }},
    }
    cevap = requests.post("https://generativelanguage.googleapis.com/v1beta/decisions",
                          headers={"x-goog-api-key": os.environ["GEMINI_API_KEY"]}, json=istek, timeout=600)
    cevap.raise_for_status()
    return cevap.json()["answers"]["soru"]["choice"]


def cevabi_cevir(cevap, secenekler):
    """Modelin yazdığını bizim seçeneğimize çevirir, örneğin DIFFERENT -> farklı."""
    for isaret, _, karsilik in secenekler:
        if cevap.strip().upper().startswith(isaret):
            return karsilik
    return "cevap yok"


# ---------- Bütün soruları sor ----------

modeller = {"qwen3_omni": qwen3_omni, "gemini": gemini, "gpt_audio_mini": gpt_audio_mini}
model_adi = sys.argv[1]
modele_sor = modeller[model_adi]

with open("ses_listesi.csv", encoding="utf-8-sig") as dosya:
    sesler = list(csv.DictReader(dosya))

with open(f"cevaplar/{model_adi}.csv", "w", encoding="utf-8-sig", newline="") as dosya:
    yazici = csv.writer(dosya)
    yazici.writerow(["ses", "test", "grup", "bicim", "dogru", "cevap"])

    for satir in sesler:
        with open(f"sesler/{satir['ses']}.wav", "rb") as ses_dosyasi:
            ses = base64.b64encode(ses_dosyasi.read()).decode()

        # Bu sese hangi testlerin sorulacağını ve doğru cevapları belirle
        if satir["tur"] == "ezgi":
            testler = {"hangi_makam": satir["dogru"]}
        elif satir["grup"] == "fark_yok":
            testler = {"ayni_mi_farkli_mi": "aynı"}
        else:
            testler = {"ayni_mi_farkli_mi": "farklı", "hangisi_tiz": satir["dogru"]}

        for test, dogru in testler.items():
            for bicim in (1, 2):
                sira = int(satir["secenek_sirasi"])
                if test == "ayni_mi_farkli_mi":
                    rol, soru, secenekler = ayni_mi_farkli_mi(bicim, sira)
                elif test == "hangisi_tiz":
                    rol, soru, secenekler = hangisi_tiz(bicim, sira)
                else:
                    rol, soru, secenekler = hangi_makam(bicim, sira, satir["grup"])

                metin = soru_metni(test, bicim, soru, secenekler)
                cevap = cevabi_cevir(modele_sor(ses, rol, metin, soru, secenekler), secenekler)
                yazici.writerow([satir["ses"], test, satir["grup"], bicim, dogru, cevap])
                print(satir["ses"], test, "->", cevap)
