# Mimari

## Genel Yaklaşım
Uygulama modüler olacak ve iş mantığı arayüzden ayrılacaktır.

## Katmanlar

### 1. UI Katmanı
Konum: `app/ui/`

Görevleri:
- ana pencere
- analiz ekranı
- ayarlar ekranı
- sonuç kartları
- uyarı gösterimi
- kullanıcı etkileşimi

Bu katmanda iş mantığı tutulmayacaktır.

### 2. Core Katmanı
Konum: `app/core/`

Görevleri:
- veri modelleri
- reçete yönetimi
- element yönetimi
- kod eşleşmesi
- hesaplama mantığı
- doğrulama işlemleri

Bu katman uygulamanın asıl iş kurallarını içerir.

### 3. OCR Katmanı
Konum: `app/ocr/`

Görevleri:
- görüntü ön işleme
- pixel bazlı field spec yönetimi
- görüntü kırpma
- pytesseract ile okuma
- metin normalizasyonu
- OCR çıktısının parse/adapt edilmesi

### 4. Storage Katmanı
Konum: `app/storage/`

Görevleri:
- JSON yükleme
- JSON kaydetme
- reçete ve ayarları okuma
- kullanıcı tarafından değiştirilen verileri saklama

### 5. Utils Katmanı
Konum: `app/utils/`

Görevleri:
- sayı dönüştürme
- string temizleme
- yol yönetimi
- log yardımcıları
- genel küçük yardımcı fonksiyonlar

## Veri Akışı
1. Kullanıcı analiz ekran görüntüsünü yükler.
2. OCR katmanı gerekli bölgeleri okur.
3. OCR çıktısı normalize edilir.
4. Core katmanı reçete eşleşmesini kontrol eder.
5. Kullanıcı verileri kontrol eder ve gerekirse düzeltir.
6. Core katmanı hesaplama yapar.
7. UI sonucu kartlar halinde gösterir.

## Mimari İlkeler
- UI içinde hesap formülü yazılmayacak
- OCR kodu UI dosyalarına gömülmeyecek
- JSON erişimi tek yerden yönetilecek
- Büyümeye açık modüler yapı korunacak
