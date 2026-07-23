# Technical Reference: Dokum Analiz Uygulamasi

For a concise project overview, see the [repository README](../README.md).

Bu proje, sabit formatlı spektrometre ekran görüntüsünden OCR ile analiz kodunu ve seçili element değerlerini okuyarak, tanımlı reçeteye göre eklenecek katkı miktarlarını hesaplayan bir masaüstü uygulamasıdır.

## Temel Amaç
Operatörün manuel yaptığı analiz okuma ve katkı hesaplama sürecini yarı otomatik hale getirmek.

## Temel Özellikler
- Spektrometre ekran görüntüsü yükleme
- OCR ile analiz kodu okuma
- OCR ile aktif element değerlerini okuma
- Manuel düzeltme desteği
- Reçeteye göre katkı hesabı
- JSON tabanlı ayar ve reçete yönetimi
- Yönetici ekranından reçete ve saflık düzenleme

## İlk Sürüm Aktif Elementleri
- Si
- Mn
- Cr
- Cu
- Sn

## Teknolojiler
- Python
- PySide6
- OpenCV
- pytesseract
- JSON

## İlk Sürüm Sınırları
- Tek cihaz / tek analiz formatı
- Sonuç geçmişi yok
- Veritabanı yok
- Bulut entegrasyonu yok
- Tam eşleşme yoksa kod otomatik seçilmez

## Çalıştırma
```bash
pip install -r requirements.txt
python main.py
