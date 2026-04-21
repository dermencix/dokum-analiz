# Döküm Analiz Uygulaması — AI Context

Bu dosya Claude ve diğer AI asistanları için proje context'idir. İnsan odaklı özet için `README.md`'ye bak.

## Proje Nedir

PySide6 tabanlı masaüstü uygulaması. Sabit formatlı spektrometre ekran görüntüsünden OCR ile:
- Analiz kodunu okur (ör. "4GGG 45-03 POTA")
- Aktif element yüzdelerini okur (24 element)
- Eşleşen reçeteyi otomatik seçer
- Reçete hedeflerine göre eklenecek katkı miktarlarını (kg) hesaplar

Kullanıcı: döküm fabrikası operatörü. Dil: Türkçe UI, Türkçe hata mesajları, Türkçe commit/kod yorumları tercih edilir.

## Çalıştırma

```bash
pip install -r requirements.txt
python main.py
```

Tesseract OCR ayrıca kurulmalı (Windows: UB-Mannheim installer, `pytesseract.pytesseract.tesseract_cmd` gerekmiyor, PATH'te bulunuyorsa).

## Test

```bash
python -m pytest tests/ -q
```

14 test. Kod değişikliğinden sonra mutlaka çalıştır.

## Mimari (Katmanlar)

Her katman dar sorumluluklu. **UI katmanında iş mantığı YAZILMAZ**, OCR kodu UI'a gömülmez, JSON erişimi tek yerden.

```
app/
  ui/          -> PySide6 ekranları (analysis_page, settings_page, main_window)
  core/        -> İş mantığı (element_service, recipe_service, matching_service,
                  calculation_service, validation_service, models)
  ocr/         -> OCR pipeline (spectrometer_reader, spectrometer_regions,
                  spectrometer_adapter, spectrometer_preprocess, spectrometer_normalize)
  storage/     -> JSON loader/saver (config_loader, config_saver, json_store)
config/
  element_definitions.json   -> Element listesi (source of truth)
  recipes.json               -> Reçeteler (source of truth)
  app_settings.json          -> Element sırası, flag'ler
tests/         -> pytest
main.py        -> Entry point, service wiring
```

### Veri Akışı

```
Görsel → spectrometer_reader (paralel OCR)
       → spectrometer_adapter (OCR field -> core key mapping)
       → SpectrometerCorePayload {analysis_code, elements: {key: float}}
       → matching_service (kod -> reçete)
       → validation_service (eksik değer / saflık kontrolü)
       → calculation_service (kg hesabı, element bazında durum)
       → UI (_show_results)
```

## Kritik "Gotcha"lar

### 1. Fe özel durum
`Fe` değerleri tam sayı (ör. 192324), **yüzde değil**. Spin box ayarı:
- Diğer elementler: `range(0, 100)`, `decimals=3`, `singleStep=0.001`, `suffix=" %"`
- Fe: `range(0, 999999)`, `decimals=0`, `singleStep=1`, suffix YOK

Bu ayar hem `analysis_page.py._build_element_rows()` hem `settings_page.py._show_recipe()` içinde var. Fe kontrolünü unutma.

### 2. P ve S — 4 ondalık basamak
Spektrometre görüntüsünde:
- Çoğu element: `0,123` (3 basamak)
- P, S: `0,0289`, `0,0088` (4 basamak)

`spectrometer_regions.py`'de p_avg ve s_avg için `expected_decimals=4`. `spectrometer_normalize.py` içindeki `score_numeric()` 4 basamaklı değerlere de 80 puan verir.

### 3. no_target durumu
Bir reçete sadece 5 element için hedef içeriyor olabilir (Si, Mn, Cr, Cu, Sn), ama aktif element sayısı 24. Hedefi olmayan element için:
- `calculation_service._calculate_element_result()` → `status="no_target"`, `required_addition_kg=0.0`
- UI → gri "Hedef Yok" gösterir (ne yeşil "Tamam" ne kırmızı "İlave Gerekli")

ValueError atmıyoruz, sessizce no_target döndürüyoruz.

### 4. OCR paralel + aktif filtre
`read_spectrometer_result(image_path, active_keys=None)`:
- `ThreadPoolExecutor` ile tüm alanları paralel okur (3–6× hızlanma)
- `active_keys` verilirse sadece o elementlerin alanları işlenir
- `kind == "text"` (analiz kodu) her zaman dahil edilir
- Numpy crop'ları `.copy()` ile alınır — thread-safe

`_OcrWorker` (analysis_page.py) aktif element key'lerini reader'a iletir.

### 5. `<0,002` değerleri
Spektrometre bazı düşük değerleri `<0,002` olarak yazar. `parse_numeric_ocr_value()` bunları **0.0** kabul eder. `config/app_settings.json` → `treat_less_than_values_as_zero: true`.

### 6. Canlı ayar güncellemesi
Ayarlar sekmesinde değişiklik kaydedildiğinde `settings_saved` sinyali fırlar. `main.py` bunu yakalayıp analiz sayfasının `refresh()` metodunu çağırır → tüm servisler ve UI elementleri JSON'dan yeniden oluşturulur. **Uygulamayı restart etmek gerekmez.**

### 7. Element sırası
`app_settings.json -> active_elements_order` spektrometre görsel sırasını takip eder:
`Fe, C, Si, Mn, P, S, Mg, Cr, Ni, Mo, Cu, Al, Ti, V, Nb, W, Co, Zr, B, As, Sn, Pb, Ce, La`

Element sırası JSON dosyasının sırası ile korunur (Python 3.7+). Yeni element eklenirse `element_definitions.json` içinde doğru yere eklenmeli.

## OCR Pipeline Detayı

### FIELD_SPECS yapısı (spectrometer_regions.py)
Her alan için:
- `field_name`: iç anahtar (ör. `p_avg`)
- `core_key`: karşılık geldiği element (ör. `P`)
- `region`: `(x, y, w, h)` pixel koordinatı — sabit 1600×700 layout'a göre
- `kind`: `"numeric"` | `"text"`
- `expected_decimals`: skorlamayı etkiler
- `preprocess_profile`: `"numeric"` | `"text"`
- `psm_modes`: genelde `(7, 8)`
- `tesseract_whitelist`: karakter kısıtı

### Skor bazlı seçim (spectrometer_normalize.py)
Her alan için 3 preprocessing varyantı × 2 PSM = 6 aday üretilir. `score_numeric` her adayı skorlar:
- `\d,\d{2}` → 100
- `\d,\d{3}` veya `\d,\d{4}` → 80
- `\d+,\d{2,4}` → 50
- `expected_decimals` eşleşirse +30
- Virgül içerirse +10

En yüksek skorlu aday seçilir. Yeni format eklerken bu skorlamayı gözden geçir.

## Hesaplama Formülü

```
eklenecek_kg = (hedef% - mevcut%) × toplam_kg / (saflık / 100)
```

Kurallar:
- `mevcut >= hedef` → 0 kg, `status="ok"`
- `mevcut < hedef` → formül, `status="addition_required"`
- Reçetede hedef yok → 0 kg, `status="no_target"`
- `saflık <= 0` → `ValueError`

## UX Kuralları

Kullanıcı isteği üzerine tüm sayısal input'larda:
- **Click → hepsi seçili**: `FocusIn` event + `QTimer.singleShot(0, obj.selectAll)` (MouseButtonPress sonrası MouseButtonRelease seçimi iptal ettiği için FocusIn kullanılır)
- **Enter → alt satıra geç**: `eventFilter` içinde Key_Return/Key_Enter yakalanır, sonraki spin box'a focus verilir
- **Step 0.001**: `setSingleStep(0.001)` (Fe hariç)

Bu pattern `analysis_page.py` ve `settings_page.py` içinde tekrarlanır. Yeni input eklenirken aynı pattern uygulanmalı.

## Veri Modelleri (core/models.py)

```python
Element(key, display_name, active, purity, aliases, unit)
Recipe(code, display_name, aliases, targets: dict[str, float])
ElementCalculationResult(element_key, current_value, target_value,
                         required_addition_kg, status)
```

`status` değerleri: `"ok"`, `"addition_required"`, `"no_target"`.

## Yaygın Hataları Önle

- **Recipe'ye yeni element targets eklerken:** `element_definitions.json`'da o element aktif olmalı.
- **Yeni OCR alanı eklerken:** `spectrometer_regions.py` + `element_definitions.json` + (gerekirse) `app_settings.json -> active_elements_order` + testler. Hepsi birden güncellenmezse OCR takılır.
- **`expected_decimals` hatalı olursa:** OCR yanlış adayı seçer. Spektrometre görselinde değerin gerçekte kaç basamağı var ona bak.
- **Thread safety:** `spectrometer_reader` paralel çalışıyor. cv2 crop'ları `.copy()` ile al, shared state kullanma.

## Git Commit Stili

```
Kısa özet (imperative, < 70 char)

Detay 1
Detay 2
```

Türkçe veya İngilizce. Mevcut commit log'una bak tutarlı olsun.

## Dev Server Yapılandırması

`.claude/launch.json` — dev server tanımı yok (bu masaüstü app).
