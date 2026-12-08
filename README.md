# AML İzleme Prototipi

Python ve PostgreSQL ile geliştirilmiş, kural tabanlı bir kara para aklamayı önleme (AML) işlem izleme prototipi. Çalışmada **tamamen sahte veri** kullanılmıştır; gerçek müşteri veya işlem verisi içermez.

## Amaç
Bir aracı kurumdaki işlem izleme sürecinin temel mantığını göstermek: işlemler kurallarla taranır, şüpheli görünenler uyarı olarak işaretlenir ve bir uyum görevlisinin incelemesine sunulur.

## Kullanılan araçlar
- Python (pandas)
- PostgreSQL 18 ve pgAdmin
- SQL (GROUP BY, HAVING, self join)

## Kurallar
| Kod | Kural | Açıklama |
|-----|-------|----------|
| K1 | Parçalama (structuring) | 3 gün içinde, limitin hemen altında (45.000-50.000) en az 3 işlem |
| K2 | Hızlı giriş-çıkış | Yatırılan paranın 24 saat içinde yaklaşık aynı tutarda çekilmesi |
| K3 | Alışılmadık tutar | Müşterinin kendi ortalamasının çok üzerinde işlem (yalnızca Python'da) |
| K4 | Yüksek riskli ülke | Yüksek riskli kabul edilen ülkelerle yapılan yüksek tutarlı işlemler |

## Dosyalar
- `aml_prototip.py`: sahte veri üretir, dört kuralı çalıştırır, `islemler.csv` ve `uyarilar.csv` oluşturur
- `aml_kurallari.sql`: K1, K2 ve K4 kurallarının PostgreSQL karşılığı

## Çalıştırma
1. `pip install pandas`
2. `python aml_prototip.py`
3. Oluşan `islemler.csv` dosyasını PostgreSQL'de `islemler` tablosuna aktarıp `aml_kurallari.sql` sorgularını çalıştırın.

## Doğrulama
Veriye kasıtlı olarak üç şüpheli müşteri gömülmüştür (901: parçalama, 902: hızlı giriş-çıkış, 903: yüksek riskli ülke). Kurallar hem Python'da hem SQL'de bu müşterileri yakalamaktadır.

## Sınırlar ve geliştirme fikirleri
- Kurallar basit eşiklere dayanır; gerçek sistemlerde eşikler müşteri riskine göre ayarlanır.
- K3 kuralı yüksek sayıda yanlış alarm üretir. Müşteri segmentine göre eşik ayarlamak yanlış alarmları azaltabilir.
- Uyarılar yalnızca bir ön elemedir; şüpheli işlem bildirimi kararı uyum görevlisinin değerlendirmesine bağlıdır.
