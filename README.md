# NöroPost

NöroPost, sosyal medya gönderilerini paylaşmadan önce görsel dikkat, metinsel beyin aktivasyonu ve viral potansiyel açısından analiz eden Streamlit tabanlı bir MVP uygulamasıdır.

## Mimari

Proje Clean Architecture katmanlarına ayrılmıştır:

- `presentation/`: Streamlit arayüzü ve HTML rapor indirme
- `application/`: analiz use case akışı, validasyon, cache kontrolü ve paralel orkestrasyon
- `domain/`: framework bağımsız modeller, portlar ve skor kuralları
- `infrastructure/`: Gemini, TRIBE v2 ve cache adapterları

## Kurulum

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Bu makinede Python 3.13 `ensurepip` temp izin hatası verdiği için çalışma ortamı şu alternatif yöntemle oluşturuldu:

```powershell
python -m venv --without-pip .venv313x
python -m pip --python .venv313x install pip
.\.venv313x\Scripts\python.exe -m pip install -r requirements.txt
```

## API ve Model Erişimi

Gemini API key Google hesabıyla Google AI Studio üzerinden alınır. Key hazır olduğunda `.env` içine eklenmelidir:

```env
GEMINI_API_KEY=senin_gemini_keyin
```

TRIBE v2 gerçek entegrasyonu `facebookresearch/tribev2` resmi kodu ve `facebook/tribev2` model adıyla hazırlanmıştır. İlk çalıştırmada Hugging Face üzerinden model dosyaları indirilebilir. Model veya text encoder gated erişim isterse Hugging Face hesabından erişim isteyip token oluşturmak gerekir:

```env
HF_TOKEN=senin_huggingface_tokenin
```

Meta Llama erişim onayı beklenirken uygulama bloklanmasın diye geçici bir Gemini fallback katmanı vardır. Bu katman gerçek TRIBE adapterını silmez; önce TRIBE denenir, gated Llama erişimi gibi bir hata alınırsa metinsel beyin aktivasyonu tahmini Gemini ile üretilir. Onay geldiğinde aynı kod otomatik olarak TRIBE sonucunu kullanır.

## Çalıştırma

```powershell
$env:HOME=(Resolve-Path ".cache/runtime_home").Path
$env:USERPROFILE=$env:HOME
.\.venv313x\Scripts\python.exe -m streamlit run presentation/app.py --browser.gatherUsageStats false
```

## Analiz Modları

1. **Kendi İçeriğini Test Et**: paylaşma kararı ve iyileştirme önerileri üretir.
2. **Rakip / İlham İçeriği Analiz Et**: başarılı görünen içeriğin hook, duygu ve viral yapı mekanizmasını açıklar.

## Skor Formülleri

Viral güç skoru:

```text
(brain_activation_score * 0.60 + visual_score * 0.40) * 100
```

Dikkat skoru:

```text
(brain_activation_score * 0.50 + hook_strength * 0.35 + visual_score * 0.15) * 100
```

## Kısıtlar

- Video, sosyal medya linkinden veri çekme, login, veritabanı ve PDF üretimi MVP kapsamında değildir.
- Gemini API key yoksa görsel analiz ve rapor üretimi çalışmaz; uygulama kullanıcıya anlaşılır hata gösterir.
- TRIBE v2 model dosyaları repoya eklenmez, manuel indirme istenmez.

## Demo Akışı

1. Uygulamayı aç.
2. Analiz modunu seç.
3. JPG/PNG görsel yükle.
4. Başlık veya açıklama metni gir.
5. Analiz et.
6. Skorları, tahmini etki alanlarını, önerileri ve HTML raporu göster.
