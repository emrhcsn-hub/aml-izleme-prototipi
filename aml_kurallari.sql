-- AML işlem izleme prototipi: SQL kuralları (PostgreSQL)
-- Tablo: islemler(musteri_no, zaman, tutar, tur, ulke, islem_id)

-- K1: Parçalama şüphesi
-- 3 gün içinde, limitin hemen altında (45.000-50.000) en az 3 işlem
SELECT musteri_no,
       COUNT(*)   AS islem_sayisi,
       SUM(tutar) AS toplam_tutar,
       MIN(zaman) AS ilk_islem,
       MAX(zaman) AS son_islem
FROM islemler
WHERE tutar >= 45000 AND tutar < 50000
GROUP BY musteri_no
HAVING COUNT(*) >= 3
   AND MAX(zaman) - MIN(zaman) <= INTERVAL '3 days';

-- K2: Hızlı para girişi-çıkışı
-- Yatırımın 24 saat içinde yaklaşık aynı tutarın çekilmesi
SELECT y.musteri_no,
       y.zaman AS yatirma_zamani,
       y.tutar AS yatirma_tutari,
       c.zaman AS cekme_zamani,
       c.tutar AS cekme_tutari
FROM islemler y
JOIN islemler c
  ON  y.musteri_no = c.musteri_no
  AND y.tur = 'yatirma'
  AND c.tur = 'cekme'
  AND c.zaman >  y.zaman
  AND c.zaman <= y.zaman + INTERVAL '24 hours'
  AND c.tutar BETWEEN y.tutar * 0.9 AND y.tutar * 1.05
WHERE y.tutar >= 20000;

-- K4: Yüksek riskli ülke ve yüksek tutar
SELECT islem_id, musteri_no, zaman, tutar, ulke
FROM islemler
WHERE ulke IN ('XX', 'YY')
  AND tutar >= 100000;
