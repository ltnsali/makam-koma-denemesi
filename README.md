# Makam ve koma denemesi

Sesi dinleyip soruya cevap veren yapay zekâ modelleri, Türk müziğindeki çok küçük perde farklarını (komayı) duyabiliyor mu? Bu depoda denemenin kodları ve modellerin verdiği cevaplar var. Kodlar, denemede kullanılan daha uzun sürümün sadeleştirilmiş hâlidir.

Üç test var:

1. İki nota aynı mı, farklı mı?
2. Hangi nota daha tiz?
3. Ezgi hangi makamda?

## Çalıştırma

Yalnızca sonuç tablolarını görmek için, Python kurulu bir bilgisayarda:

```
python 4_sonuclari_say.py
```

Baştan yapmak için:

1. `pip install -r requirements.txt`
2. [SymbTr sayfasından](https://doi.org/10.5281/zenodo.15470412) `txt_v3.zip` dosyasını indirip bu klasörde açın (`txt_v3` klasörü oluşmalı).
3. `python 1_sesleri_uret.py`
4. `python 2_modellere_sor.py gemini` (ya da `gpt_audio_mini`, `qwen3_omni`)
5. `python 3_olcum_programi.py` (birkaç dakika sürer)
6. `python 4_sonuclari_say.py`

4. ve 5. adımlar `cevaplar` klasöründeki kayıtlı cevapların üzerine yazar.

Modellere bağlanmak için gerekenler:

- **Gemini Decision 2:** Google AI Studio'dan alınan anahtar, `GEMINI_API_KEY` ortam değişkeninde. Ücretsiz sürümde Google gönderilen sesleri kullanabilir.
- **gpt-audio-mini:** Azure'daki modelin adresi `GPT_AUDIO_ADRES`, anahtarı `GPT_AUDIO_ANAHTAR` ortam değişkeninde. Ücretlidir.
- **Qwen3-Omni:** [llama.cpp](https://github.com/ggml-org/llama.cpp) ile kendi bilgisayarınızda çalışır, yaklaşık 32 GB bellek ister:
  `llama-server -m Qwen3-Omni-30B-A3B-Instruct-Q8_0.gguf --mmproj mmproj-Qwen3-Omni-30B-A3B-Instruct-bf16.gguf -c 4096 --jinja --port 8080`

## Dosyalar

- `1_sesleri_uret.py`: iki notalı sesleri ve makam ezgilerini üretir.
- `2_modellere_sor.py`: sesleri modellere dinletir, soruları sorar, cevapları kaydeder.
- `3_olcum_programi.py`: aynı soruları yapay zekâ kullanmadan, sesin perdesini ölçerek cevaplar.
- `4_sonuclari_say.py`: cevapları sayar, tabloları yazar.
- `symbtr.py`: SymbTr nota dosyalarını okur.
- `eserler.csv`: Test 3'te kullanılan 40 şarkı.
- `cevaplar`: modellerin ve ölçüm programının kayıtlı cevapları.
- `ornek_sesler`: iki notalı seslerden beş örnek.

Ölçüm programının sade hâli bir şarkıda (`ussak_04`) uzun sürümden farklı karar veriyor, çünkü o şarkıda iki makamın puanı neredeyse eşit. Bu yüzden 5. adımdan sonra Uşşak-Bûselik satırında 38 yerine 40 görünür.

## Veri

Notalar: M. Kemal Karaosmanoğlu, SymbTr v3.0, [doi.org/10.5281/zenodo.15470412](https://doi.org/10.5281/zenodo.15470412), CC BY 4.0. Nota dosyaları bu depoda yoktur; ezgiler bu notalardan üretilir.
