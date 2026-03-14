# MVP Gereksinimleri

## Kullanıcı Akışı
1. Kullanıcı uygulamayı açar.
2. Analiz ekranında görüntü yükler.
3. Sistem OCR ile analiz kodunu okur.
4. Sistem OCR ile aktif element değerlerini okur.
5. Okunan değerler ilgili input alanlarına doldurulur.
6. Kullanıcı isterse değerleri manuel düzeltir.
7. Kullanıcı toplam sıvı metal miktarını girer.
8. Kod tam eşleşiyorsa reçete otomatik seçilir.
9. Kod eşleşmiyorsa kullanıcı reçeteyi elle seçer.
10. Kullanıcı hesaplama başlatır.
11. Sonuçlar kartlar halinde gösterilir.
12. OCR uyarıları görünür biçimde kullanıcıya sunulur.

## Gerekli Girdiler
- Analiz ekran görüntüsü
- Toplam sıvı metal miktarı (kg)
- Reçete / döküm kodu
- Aktif element mevcut değerleri

## Çıktılar
- Her aktif element için:
  - mevcut değer
  - hedef değer
  - durum
  - eklenecek miktar (kg)
- OCR uyarıları
- Seçilen reçete bilgisi

## İş Kuralları
- Sadece ekleme hesabı yapılır
- Mevcut >= hedef ise sonuç 0 kg olur
- Mevcut < hedef ise formül uygulanır
- `<x` biçimindeki OCR sonucu 0 kabul edilir
- Eksik veri varsa kullanıcıya açık uyarı verilir
- OCR sonuçları kullanıcı tarafından düzenlenebilir

## Hesaplama Formülü
Eklenecek (kg) = ((Hedef % - Mevcut %) × Toplam Kütle) / (Saflık / 100)

## Zorunlu Kalite Beklentileri
- Sistem sessizce işlem yapmamalı
- OCR belirsizlikleri kullanıcıya gösterilmeli
- Hatalı veya eksik veri gizlenmemeli