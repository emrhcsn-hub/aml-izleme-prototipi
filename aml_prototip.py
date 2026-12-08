"""
Kural tabanlı AML işlem izleme prototipi (tamamen sahte veriyle).
Çalıştırma:  pip install pandas   ->   python aml_prototip.py
Çıktılar: islemler.csv (sahte veri), uyarilar.csv (işaretlenen işlemler)
"""
import random
from datetime import datetime, timedelta

import pandas as pd

random.seed(42)

LIMIT = 50_000  # varsayımsal bildirim/izleme eşiği (TL)
YUKSEK_RISKLI_ULKELER = {"XX", "YY"}  # temsili; gerçekte güncel listelerle değiştirilir
ULKELER = ["TR"] * 18 + ["DE", "GB", "XX", "YY"]
TURLER = ["yatirma", "cekme", "havale"]


def sahte_veri_uret(musteri_sayisi=300, islem_sayisi=4000):
    baslangic = datetime(2026, 1, 1)
    satirlar = []
    for _ in range(islem_sayisi):
        satirlar.append({
            "musteri_no": random.randint(1, musteri_sayisi),
            "zaman": baslangic + timedelta(minutes=random.randint(0, 60 * 24 * 90)),
            "tutar": round(random.lognormvariate(8.5, 0.8), 2),  # çoğunlukla küçük tutarlar
            "tur": random.choice(TURLER),
            "ulke": random.choice(ULKELER),
        })

    # Kasıtlı şüpheli desenler gömüyoruz
    # 1) Parçalama: limitin hemen altında tekrarlanan işlemler (musteri 901)
    t = datetime(2026, 2, 10, 10, 0)
    for i in range(6):
        satirlar.append({"musteri_no": 901, "zaman": t + timedelta(hours=i * 3),
                         "tutar": random.uniform(47_000, 49_500), "tur": "yatirma", "ulke": "TR"})
    # 2) Hızlı giriş-çıkış: yatırıp kısa sürede çekme (musteri 902)
    t = datetime(2026, 3, 5, 14, 0)
    satirlar.append({"musteri_no": 902, "zaman": t, "tutar": 180_000, "tur": "yatirma", "ulke": "TR"})
    satirlar.append({"musteri_no": 902, "zaman": t + timedelta(hours=2), "tutar": 178_000, "tur": "cekme", "ulke": "TR"})
    # 3) Yüksek riskli ülke + yüksek tutar (musteri 903)
    satirlar.append({"musteri_no": 903, "zaman": datetime(2026, 3, 20, 3, 30),
                     "tutar": 250_000, "tur": "havale", "ulke": "XX"})

    df = pd.DataFrame(satirlar).sort_values("zaman").reset_index(drop=True)
    df["islem_id"] = df.index + 1
    return df


def kurallari_calistir(df):
    uyarilar = []

    # Kural 1: Parçalama (structuring) -> 3 gün içinde, limitin %90-100'ü arasında en az 3 işlem
    alt_bant = df[(df["tutar"] >= LIMIT * 0.9) & (df["tutar"] < LIMIT)]
    for musteri, grup in alt_bant.groupby("musteri_no"):
        if len(grup) >= 3 and (grup["zaman"].max() - grup["zaman"].min()) <= timedelta(days=3):
            for _, r in grup.iterrows():
                uyarilar.append((r["islem_id"], musteri, "K1 Parçalama şüphesi"))

    # Kural 2: Hızlı para girişi-çıkışı -> yatırımın 24 saat içinde %90+ kadarının çekilmesi
    for musteri, grup in df.groupby("musteri_no"):
        yatirmalar = grup[grup["tur"] == "yatirma"]
        cekmeler = grup[grup["tur"] == "cekme"]
        for _, y in yatirmalar[yatirmalar["tutar"] >= 20_000].iterrows():
            ilgili = cekmeler[(cekmeler["zaman"] > y["zaman"]) &
                              (cekmeler["zaman"] <= y["zaman"] + timedelta(hours=24)) &
                              (cekmeler["tutar"] >= y["tutar"] * 0.9) &
                              (cekmeler["tutar"] <= y["tutar"] * 1.05)]
            for _, c in ilgili.iterrows():
                uyarilar.append((y["islem_id"], musteri, "K2 Hızlı giriş-çıkış"))
                uyarilar.append((c["islem_id"], musteri, "K2 Hızlı giriş-çıkış"))

    # Kural 3: Müşterinin kendi ortalamasına göre çok yüksek tutar (ort + 3 standart sapma)
    istatistik = df.groupby("musteri_no")["tutar"].agg(["mean", "std", "count"])
    for _, r in df.iterrows():
        ist = istatistik.loc[r["musteri_no"]]
        if ist["count"] >= 5 and r["tutar"] > ist["mean"] + 3 * (ist["std"] or 0) and r["tutar"] > 20_000:
            uyarilar.append((r["islem_id"], r["musteri_no"], "K3 Alışılmadık yüksek tutar"))

    # Kural 4: Yüksek riskli ülke ve yüksek tutar
    risk = df[(df["ulke"].isin(YUKSEK_RISKLI_ULKELER)) & (df["tutar"] >= 100_000)]
    for _, r in risk.iterrows():
        uyarilar.append((r["islem_id"], r["musteri_no"], "K4 Yüksek riskli ülke"))

    sonuc = pd.DataFrame(uyarilar, columns=["islem_id", "musteri_no", "kural"]).drop_duplicates()
    return sonuc.merge(df, on=["islem_id", "musteri_no"]).sort_values(["musteri_no", "zaman"])


if __name__ == "__main__":
    veri = sahte_veri_uret()
    veri.to_csv("islemler.csv", index=False)
    uyari = kurallari_calistir(veri)
    uyari.to_csv("uyarilar.csv", index=False)
    print(f"Toplam işlem: {len(veri)} | Uyarı sayısı: {len(uyari)}")
    print(uyari[["musteri_no", "kural", "zaman", "tutar", "tur"]].head(20).to_string(index=False))
