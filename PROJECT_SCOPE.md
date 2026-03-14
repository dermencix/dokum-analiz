
---

## 2. `PROJECT_SCOPE.md`


```md
# Proje Kapsamı

## Proje Tanımı
Bu uygulama, sabit formatlı spektrometre ekran görüntüsünden analiz kodunu ve aktif element değerlerini OCR ile okuyup, seçili reçeteye göre eklenecek katkı miktarlarını hesaplayan masaüstü bir yardımcı uygulamadır.

## Hedef Kullanıcılar
- Operatör
- Yönetici / reçete güncelleyen kişi

## Temel Problemler
- Spektrometre çıktısı cihazdan kolayca Excel’e aktarılamıyor
- Analiz değerleri manuel okunuyor
- Reçete seçimi ve katkı hesabı elle yapılıyor
- Süreç hata yapmaya açık

## İlk Sürümde Olacaklar
- PySide6 masaüstü uygulama
- JSON tabanlı veri saklama
- OCR ile analiz kodu okuma
- OCR ile Si, Mn, Cr, Cu, Sn değerlerini okuma
- Manuel giriş ve düzeltme
- Toplam sıvı metal giriş alanı
- Reçete seçimi
- Tam eşleşme varsa analiz koduna göre otomatik reçete seçimi
- Tam eşleşme yoksa kullanıcının elle reçete seçmesi
- Sonuçların kart biçiminde gösterimi
- Ayarlar ekranından:
  - saflık güncelleme
  - reçete ekleme/düzenleme/silme
  - element aktif/pasif yönetimi

## İlk Sürümde Olmayacaklar
- Çoklu cihaz desteği
- Çoklu analiz formatı
- Veritabanı
- Kullanıcı/rol yönetimi
- Geçmiş kayıt ekranı
- Fuzzy matching
- Otomatik en yakın reçete önerisi
- El yazısı nottan canlı OCR veri alma
- PDF/Excel export

## Temel Varsayımlar
- Analiz ekran görüntüsü hep aynı formatta gelecektir
- OCR sabit layout mantığı ile çalışacaktır
- Aktif elementler başlangıçta 5 tanedir
- `<0,002` gibi değerler hesapta 0 kabul edilecektir
- Sistem sessizce hata yutmayacaktır

## Başarı Kriterleri
- Analiz kodu güvenilir şekilde okunabilmeli
- Aktif elementler okunup kullanıcıya gösterilebilmeli
- Kullanıcı okunan değerleri düzeltebilmeli
- Hesaplama sonuçları doğru ve anlaşılır olmalı
