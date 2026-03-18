# Alınan Kararlar

## Teknoloji
- Uygulama türü: PySide6 masaüstü uygulaması
- Programlama dili: Python
- OCR: pytesseract
- Görüntü ön işleme: OpenCV
- Veri saklama: JSON

## OCR Kararları
- Genel tablo OCR yerine bölge bazlı OCR kullanılacak
- Aktif her element için ayrı bölge okunacak
- Analiz kodu için ayrı OCR bölgesi olacak
- Koordinatlar pixel bazlı sabit field spec olarak tutulacak
- İlk sürümde tek analiz formatı desteklenecek

## İş Kuralı Kararları
- Aktif elementler başlangıçta: Si, Mn, Cr, Cu, Sn
- `<0,002` gibi değerler 0 kabul edilecek
- Tam eşleşme varsa reçete otomatik seçilecek
- Tam eşleşme yoksa kullanıcı elle seçim yapacak
- Sistem sessizce hata vermeyecek
- OCR sonucu kullanıcıya görünür olacak

## Kapsam Kararları
- İlk sürümde sonuç geçmişi tutulmayacak
- İlk sürümde veritabanı olmayacak
- İlk sürümde fuzzy matching olmayacak
- El yazısı reçete notu canlı input olarak kullanılmayacak
