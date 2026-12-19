# Rapor şekilleri

Depo kökünde Python 3.8 veya daha yeni bir sürüm, NumPy ve Matplotlib 3.5 veya üzeriyle çalıştırın.

```bash
python3 sekil/rapor_sekilleri.py
```

Yedi şekil ve dört SVG önizlemesi bu Python betiğiyle Matplotlib kullanılarak üretilir. Şekil dosyalarının üstverisinde betiğin yolu bulunur. Gerçek ışık eğrisi paketi elinizdeyse adayların faz binlerini yeniden hesaplayabilirsiniz.

```bash
python3 sekil/rapor_sekilleri.py --lcb veri/gercek/grup03.lcb
```

| Şekil | Veri kaynağı ve kapsam |
|---|---|
| 1–2 | Z1, Z2, Z3 ve Z4 uygulamaları. Z3 örneğindeki dört puan gösterim için seçildi. |
| 3 | (a) `sonuc/yerel-olcumler/z4_iki_tur.csv`, her tur ayrı gösterilir. Z4-A için `1x8`, `IC_ESIK=256` ve `dynamic,1`, Z4-B için 512 periyotluk blok kullanıldı. (b) `z4-esit-651IUHyV` koşusundan G2 tur medyanları, `veri/z4_blok_turlari.csv`. Her iki deneyde de sekiz iş parçacığı ve tur başına bir ısınma, beş ölçüm kullanıldı. |
| 4 | `sonuc/yerel-olcumler/tablo2_sureler.csv`. Z4-B hızlanması kendi seri referansıyla, diğer eğriler tablodaki `Seri` sütunuyla hesaplandı. Ölçümler farklı oturumlardan geliyor. |
| 5 | `sonuc/yerel-olcumler/tablo5_karp_flatt.csv`. Bu grafik Tablo 5’teki serileri gösterir. |
| 6 | `D-0i1tsui6` koşusunun `veri/i3_d_p4.csv` özeti. Dört iş parçacığıyla ölçülen süreler ve BLS taramasına giren nokta sayıları birlikte gösterilir. Rapordaki Tablo 7’nin süre sütunu ayrı bir ölçüme aittir. |
| 7 | `grup03.lcb` paketindeki Sektör 61 akıları, Tablo 9’daki iki TIC için Z4-B’nin bulduğu periyot ve merkez zamanıyla katlandı. İşaretler 15 dakikalık bin medyanlarını, çubuklar aynı binin 25. ve 75. yüzdeliklerini gösterir. Bu çizimde LCB’nin normalize akıları kullanıldı. Gri bant BLS’nin tahmin ettiği geçiş penceresidir. |
