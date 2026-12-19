# Ötegezegen Avı: Grup 03 Raporu

| Alan | Değer |
|---|---|
| Grup | 03 |
| Sözcü öğrenci no | 23\*\*\*491 biçiminde |
| Depo | https://github.com/ssenanb/openmp-exoplanet-hunt-grup03 |
| Gerçek veri | Sektör 61, `grup03.lcb` |

## 1. Özet

Bu çalışmada yıldızlar arası iş dağıtımı, periyot taraması, indirgeme ve görev tabanlı arama için OpenMP yaklaşımları incelendi. Z4-B’de ortak kullanım için 512 periyotluk görev blokları seçildi; yerel sekiz iş parçacıklı karşılaştırmada bu ayar G1 ve G2’de öne çıktı, G3’te ise sıralama ölçüm turuna göre değişti. D kümesindeki 124 enjekte gezegenin 95’i geri bulundu (%76,61); 10 dakikalık önceden binleme bu oranı değiştirmedi. G2’de son strateji (Z4), 8 iş parçacığıyla (`p = P_fiz`) kendi seri referansına göre 4,639 kat hızlanma sağladı. Sektör 61’in Grup 03’e ayrılan diliminde 91 güçlü aday bulundu.


## 2. Paralelleştirme stratejisi

| Adım | Başlık | Açıklama |
| :--- | :--- | :--- |
| **Z1** | Dış yıldız döngüsünün paralelleştirilmesi | `kod/bls_paralel_z1.c` içindeki `hepsini_isle` fonksiyonunun içindeki yıldız döngüsü `#pragma omp parallel for` ile paralelleştirildi. `static`, `dynamic,1` ve `guided` schedule türleri G1, G2 ve G3 veri setleri üzerinde karşılaştırıldı. |
| **Z2** | İç paralellik | Yıldızlar sırayla işlendi. Her yıldız için `yildiz_ara()` fonksiyonundaki periyot denemeleri `omp parallel` ve `omp for` ile thread’lere dağıtıldı. Her thread, `S` ve `C` tamponlarını paralel bölge içinde bir kez ayırıp kendi denemelerinde yeniden kullandı. Her denemenin puanı `sr[k]` dizisindeki ilgili konuma yazıldı. `schedule(runtime)` üzerinden chunk boyu yeniden derleme yapılmadan değiştirildi. |
| **Z3** | Toplam ve deterministik argmax indirgemesi | `kod/bls_paralel_z3.c`, düzeltilmiş spektrumun toplamını ve kareler toplamını `reduction(+:top,top2)` ile hesaplar. `EnIyi` puanı ve periyot indeksini birlikte tutar. `declare reduction(en_iyi:...)` için her iş parçacığı `{-INFINITY, INT_MAX}` ile başlar. Birleştirmede büyük puan, eşitlikte küçük indeks seçilerek seri kural korunur. İndirgemede `schedule(static)` kullanılır. Yıldız ve periyot taramaları seridir. Toplama sırası değişebildiğinden SDE uyumu toleransla denetlenir. |
| **Z4-A** | İç içe paralellik ile birleşik strateji | G1'deki dış, G3'teki iç paralellik ve G2'deki yük dengesizliği dikkate alınarak Z1, Z2 ve Z3 adımları `kod/bls_paralel_z4-1.c` içinde birleştirildi. `omp_set_max_active_levels(2)` ile iç içe `parallel for` kullanılarak aşırı abonelik sınırlandırıldı ve tüm girdilere ortak bir strateji kuruldu. |
| **Z4-B** | Görev tabanlı arama | Tek bir OpenMP ekibinde `single`, yıldız başına bir `task` oluşturur. Her yıldızın periyotları en çok 512 denemelik bloklara ayrılır. `taskloop grainsize(1)` her bloğu aynı ekibe ayrı bir görev olarak verir. Böylece G3’te de ekip periyot taramasına birlikte katılır. Her blok kendi tamponunu kullanır ve spektrumun kendi indekslerine yazar. Bloklar tamamlanınca spektrum düzeltilir ve indirgemede eşit puanlı periyotlardan küçük indeksli olan seçilir. |
| **İ1** | Z2 üzerinde SIMD | Her noktanın faz kutusu `omp simd` ile hesaplandı ve kutu toplamları sıralı güncellendi. Geçersiz pencerelere sıfır puan verildi ve en yüksek puan `reduction(max:en)` ile bulundu. Kazanan periyodun başlangıç kutusu ve süresi seri sürümün karşılaştırma sırasıyla belirlendi. |
| **İ2** | Tahmini maliyete göre LPT sıralaması ve dinamik dağıtım | `kod/bls_paralel_i2.c`'deki `hepsini_isle` fonksiyonunda her yıldız için `n x T` maliyeti hesaplandı ve orijinal diziler korunarak indeks dizisi `qsort` ile azalan sıralandı. Yıldız döngüsü `schedule(dynamic, 1)` ile paralelleştirilerek en maliyetli yıldızların erken başlatılması sağlandı. |
| **İ3** | Önceden binleme | `kod/bls_paralel_z4_task.c`'deki `--onbin 10`, eğilim giderildikten sonra zaman ve akıyı 10 dakikalık aralıklarda ortalayarak özellikle 2 dakikalık eğrilerde BLS’nin işlediği nokta sayısını azaltır. İki koşul aynı Task sürümü ve iş parçacığı sayısıyla karşılaştırıldı. Seri referans kontrolü binleme kapalıyken yapıldı. |
| **İ4** | Z2 üzerinde paralel detrend | Her thread, ardışık bir zaman aralığının kayan medyanlarını kendi tamponu ve pencere sınırlarıyla hesapladı. Sonuçlar özgün indekslerine yazıldı. Tüm thread’ler bitince geçerli noktalar zaman sırasına göre sıkıştırıldı. |

![Şekil 1. OpenMP ile BLS aramasında iş dağıtımı](sekil/parallel_strategies.svg)

![Şekil 2. Z3 deterministik argmax ve toplamlar](sekil/deterministic_reduction.svg)

## 3. Ölçüm ortamı

**Tablo 1. Ölçüm ortamı**

| Alan | Değer |
|---|---|
| Sunucu / işlemci modeli | Yerel Lenovo IdeaPad 1 15ALC7 (82R4); AMD Ryzen 7 5700U with Radeon Graphics |
| Fiziksel çekirdek / mantıksal işlemci / NUMA düğümü | Yerel Z2: 8 / 16 / 1 |
| Çekirdek türleri (ör. P/E) ve frekans | Aynı tür 8 çekirdek (P/E ayrımı yok); dinamik frekans, sistemin bildirdiği aralık yaklaşık 0.412–4.374 GHz; boost açık. |
| Derleyiciler ve sürümleri | Yerel Z2: GCC 13.3.0 ve Clang 18.1.3 |
| Derleme bayrakları | `-O3 -march=native -fopenmp -Wall -Wextra` |
| `OMP_PLACES` / `OMP_PROC_BIND` | `cores` / `close` |
| Tekrar sayısı / raporlanan istatistik | 1 ısınma + 5 ölçüm; 5 ölçümün medyanı. |

## 4. Süre ve hızlanma

**Z4-B – Blok boyutu ve yöntem seçimi.** GCC 11.4 ile sekiz iş parçacığında 256 ve 512 periyotluk bloklar iki turda ters sırayla denendi. G2’de tur medyanları 256 için 9,732 ve 8,029 s, 512 için 3,256 ve 2,712 s oldu. 512, G1 ve G2’de iki turda da öndeydi. G3’te sıralama değişti. Ortak blok boyutu 512 seçildi.

Ayrı bir deneyde 512’lik Task sürümü, her girdi için denenen en hızlı iç içe paralellik ayarıyla karşılaştırıldı. Sekiz iş parçacığıyla, tur başına bir ısınma ve beş ölçüm yapıldı. Tabloda iki tur medyanının ortalaması verildi.

| Yerel karşılaştırma (s) | G1 | G2 | G3 |
|---|---:|---:|---:|
| Görev tabanlı, 512 periyot/blok | 2,101 | 3,692 | 1,898 |
| İç içe paralellik | 2,151 | 4,050 | 2,145 |

[13 Aralık G1–G3 bench.h kayıtları (CSV)](https://raw.githubusercontent.com/ssenanb/openmp-exoplanet-hunt-grup03/main/sonuc/olcumler.csv) — Bu arşiv ayrı bir ölçüm oturumuna aittir. Yukarıdaki iki turluk karşılaştırmanın ham kayıtları arşivde yoktur.

Task sürümü en büyük farkı G2’de sağladı. G3’te süreler yakındı ve önde olan yöntem tura göre değişti. Deney kayıtları `z4-esit-651IUHyV/sonuclar.csv` ve `nested-tarama-xyZWF3zw/sureler.csv` dosyalarındadır.

[![Şekil 3. Z4 yöntem ve periyot blok boyutu seçimi](sekil/onizleme/z4_strategy_selection.svg)](sekil/z4_strategy_selection.pdf)


Tablo 2–6 altındaki bağlantılar, 13 Aralık’ta kaydedilen 199 özgün ölçüm satırını açar. Her süre beş tekrarın medyanıdır. Arşiv seri referansları içermez ve Z4 ile İ2 için tablolardaki tüm değerleri doğrulamaya yetmez.

**Tablo 2.1. Süre (s): T_seri = 9.994, girdi: G1-ffi.lcb , derleyici: gcc-13.3** 

| p | Seri | Dış, `static` | Dış, `dynamic,1` | İç (periyot) | Son strateji (Z4) |
|---|---|---|---|---|---|
| 1 | 9.994 | 8.964 | 9.395 | 10.390 | 9.143 |
| 2 | | 5.474 | 5.403 | 6.307 | 5.651 |
| 4 | | 3.204 | 3.265 | 4.248 | 3.307 |
| 8 | | 1.969 | 1.975 | 2.577 | 2.101 |
| 16 | | 1.867 | 1.879 | 2.341 | 1.912 |
| P_fiz = 8 | | 1.969 | 1.975 | 2.577 | 2.101 |
| P_mant = 16 | | 1.867 | 1.879 | 2.341 | 1.912 |

[13 Aralık G1–G3 bench.h kayıtları (CSV)](https://raw.githubusercontent.com/ssenanb/openmp-exoplanet-hunt-grup03/main/sonuc/olcumler.csv)

**Tablo 2.1** incelendiğinde, tüm stratejiler `P_fiz = 8` seviyesine kadar belirgin hızlanma sağlarken `P_mant = 16`'da kazanım doyuma ulaşmaktadır. Dengeli iş yükü nedeniyle en iyi sonuçlar dış paralellikte elde edilmiştir. Periyot düzeyindeki iç paralellik ise tekrarlı paralel bölge ve indirgeme ek yükü yüzünden en yavaş yöntem olmuştur. Son strateji, G1 üzerinde dış paralelliğe oldukça yakın bir performans sergilemiştir.


**Tablo 2.2. Süre (s): T_seri = 18.804, girdi: G2-karisik.lcb, derleyici: gcc-13.3** 

| p | Seri | Dış, `static` | Dış, `dynamic,1` | İç (periyot) | Son strateji (Z4) |
|---|---|---|---|---|---|
| 1 | 18.804 | 18.927 | 17.905 | 17.185 | 18.999 |
| 2 | | 20.577 | 12.751 | 9.866 | 10.501 |
| 4 | | 10.250 | 12.597 | 5.977 | 6.069 |
| 8 | | 8.427 | 8.719 | 4.414 | 3.692 |
| 16 | | 8.686 | 10.349 | 3.844 | 2.815 |
| P_fiz = 8 | | 8.427 | 8.719 | 4.414 | 3.692 |
| P_mant = 16 | | 8.686 | 10.349 | 3.844 | 2.815 |

[13 Aralık G1–G3 bench.h kayıtları (CSV)](https://raw.githubusercontent.com/ssenanb/openmp-exoplanet-hunt-grup03/main/sonuc/olcumler.csv)

**Tablo 2.2** incelendiğinde, dış paralellik `P_fiz = 8` sonrasında doyuma ulaşıp yavaşlamaktadır. Periyot düzeyindeki iç paralellik uzun yıldızları bölerek süreyi `P_mant = 16`'da 3.844 s'ye indirirken, en iyi performans dış ve iç paralelliği birlikte kullanan son strateji (Z4) ile elde edilmiştir.


**Tablo 2.3. Süre (s): T_seri = 11.124, girdi: G3-uzun.lcb , derleyici: gcc-13.3** 

| p | Seri | Dış, `static` | Dış, `dynamic,1` | İç (periyot) | Son strateji (Z4) |
|---|---|---|---|---|---|
| 1 | 11.124 | 7.712 | 10.257 | 7.312 | 9.254 |
| 2 | | 11.359 | 8.144 | 6.371 | 4.936 |
| 4 | | 9.706 | 8.070 | 3.378 | 2.951 |
| 8 | | 10.359 | 10.139 | 2.304 | 1.898 |
| 16 | | 15.435 | 11.343 | 1.932 | 1.665 |
| P_fiz = 8 | | 10.359 | 10.139 | 2.304 | 1.898 |
| P_mant = 16 | | 15.435 | 11.343 | 1.932 | 1.665 |

[13 Aralık G1–G3 bench.h kayıtları (CSV)](https://raw.githubusercontent.com/ssenanb/openmp-exoplanet-hunt-grup03/main/sonuc/olcumler.csv)

**Tablo 2.3** incelendiğinde, dış paralellik çekirdekleri besleyemediği için ölçeklenememektedir (`P_mant = 16`'da `static 15.435 s`, `dynamic,1 11.343 s`). Buna karşın periyot düzeyindeki iç paralellik uzun taramaları parçalayarak süreyi`P_mant = 16`'da 1.932 s'ye çekerken, en yüksek hızlanma son strateji (Z4) ile elde edilmiştir.

[![Şekil 4. G1, G2 ve G3 hızlanması](sekil/onizleme/scalability.svg)](sekil/scalability.pdf)


**Tablo 3. Hızlanma S = T_seri / T_p ve verim E = S / p, p = P_fiz**

| Girdi | Dış dyn.: S | Dış dyn.: E | İç: S | İç: E | Son strateji: S | Son strateji: E |
|---|---|---|---|---|---|---|
| G1-ffi | 5.061 | 0.633 | 3.878 | 0.485 | 4.717 | 0.590 |
| G2-karisik | 2.157 | 0.270 | 4.260 | 0.533 | 4.639 | 0.580 |
| G3-uzun | 1.097 | 0.137 | 4.827 | 0.603 | 4.779 | 0.597 |

[13 Aralık G1–G3 bench.h kayıtları (CSV)](https://raw.githubusercontent.com/ssenanb/openmp-exoplanet-hunt-grup03/main/sonuc/olcumler.csv)

**Tablo 4. Verim hızı, p = P_fiz, son strateji.** "Katlama hızı" = Σ (n_kullanilan × n_periyot) / süre; çıktı CSV'sinden hesaplanmaktadır.

| Girdi | yıldız/s | katlama hızı (10⁹ nokta·periyot/s) |
|---|---|---|
| G1-ffi | 30.457 | 0.629 |
| G2-karisik | 2.167 | 1.393 |
| G3-uzun | 0.527 | 1.481 |

[13 Aralık G1–G3 bench.h kayıtları (CSV)](https://raw.githubusercontent.com/ssenanb/openmp-exoplanet-hunt-grup03/main/sonuc/olcumler.csv)

**Tablo 5. Karp–Flatt deneysel seri payı e = (1/S − 1/p) / (1 − 1/p)**

| p | G2, son strateji: e | G3, iç: e | G3, iç + paralel detrend (İ4): e |
|---|---|---|---|
| 2 | 0.2264 | 0.1456 | -0.1504 |
| 4 | 0.1392 | 0.0716 | 0.0640 |
| 8 | 0.1035 | 0.0939 | 0.0618 |
| P_fiz = 8 | 0.1035 | 0.0939 | 0.0618 |

[13 Aralık G1–G3 bench.h kayıtları (CSV)](https://raw.githubusercontent.com/ssenanb/openmp-exoplanet-hunt-grup03/main/sonuc/olcumler.csv)

[![Şekil 5. Karp–Flatt deneysel seri payı](sekil/onizleme/karp_flatt.svg)](sekil/karp_flatt.pdf)


**Tablo 6. Schedule ve strateji karşılaştırması, p = P_fiz, süre (s)**

| Strateji | G1-ffi | G2-karisik | G3-uzun |
|---|---|---|---|
| Dış, `static` | 1.969 | 8.427 | 10.359 |
| Dış, `dynamic,1` | 1.975 | 8.719 | 10.139 |
| Dış, `guided` | 2.001 | 10.821 | 7.348 |
| Dış, LPT + `dynamic,1` (İ2) | 2.490 | 11.118 | 17.023 |
| İç, chunk = 1 | 2.577 | 4.414 | 2.304 |
| İç içe / task + taskloop (Z4) | 2.101 | 3.692 | 1.898 |
| İç + `simd` (İ1) | 1.060 | 3.190 | 1.735 |

[13 Aralık G1–G3 bench.h kayıtları (CSV)](https://raw.githubusercontent.com/ssenanb/openmp-exoplanet-hunt-grup03/main/sonuc/olcumler.csv) — Arşivdeki İ2 ve Z4 süreleri tablodaki değerlerden farklıdır.

Tablo 5 ve 6’daki iç paralellik sonuçları yerel GCC ölçümleridir (`dynamic,1`, P_fiz = 8). Tablo 6’daki dış paralellik (Z1) satırları da aynı makinede ölçüldü. G3’te 8 thread ile hesaplanan Karp–Flatt değeri, iç paralellikte 0.0939 iken paralel detrend (İ4) ile 0.0618’e düştü. Bu değer senkronizasyon ve yük dengesizliğinin etkilerini de içerir.

Süreler, İ1 ve İ4 ayrı kaynak dosyalarına taşınmadan önce Z2 üzerinde ayrı ayrı ölçüldü. G3’te 8 thread ile GCC medyanı paralel detrend uygulandığında 2.217 s’den 1.940 s’ye düştü. Clang ile aynı karşılaştırmada 2.256 s ve 1.745 s ölçüldü.

İ1 için Clang ile 8 thread’de G1, G2 ve G3 süreleri sırasıyla 2.421 s, 3.423 s ve 1.544 s oldu. İ1 derlemesinde `-fno-trapping-math` kullanıldı. GCC’nin `-fopt-info-vec` çıktısında faz indeksi ve kutu puanı döngüleri şöyle görünüyor.

**Tablo 6**’da 8 iş parçacığıyla yapılan dış paralellik ölçümlerinde G1’de `static` (1.969 s) ve `dynamic,1` (1.975 s) birbirine çok yakın sonuç verdi. G2’de en kısa süreyi `static` (8.427 s), G3’te ise `guided` (7.348 s) verdi. Her üç girdide de `LPT + dynamic,1` uygulaması `dynamic,1` ayarından daha uzun sürdü.

```text
kod/bls_paralel_i1.c:217:34: optimized: loop vectorized using 32 byte vectors
kod/bls_paralel_i1.c:237:32: optimized: loop vectorized using 32 byte vectors
```

**İ5 – Donanım ve İş Parçacığı Yerleştirme Değerlendirmesi.**  Ana makinede olmasa da bir ekip üyesinin yerelindeki $P_{\text{fiz}} = 14$, $P_{\text{mant}} = 20$ (6P/8E) hibrit denemelerinde zamanlama belirgin etkilenir: OMP_PLACES=cores çekirdek içi çekişmeyi önler, threads yürütme birimlerini paylaşır; close yerelliği korur, spread düşük p'de bile işi E-core'a düşürebilir. Hız farkında static bariyerde E-core bekletirken dynamic, 1 asimetriyi dengeler.


## 5. Doğruluk ve geri bulma

**Z3 – Yerel doğrulama.** Z3 sürümü Linux/VMware’de GCC 11.4.0 ve Clang 14 ile `-O3 -march=native -fopenmp -Wall -Wextra` kullanılarak derlendi. Her iki derleyicide `OMP_PLACES=cores` ve `OMP_PROC_BIND=close` ile aşağıdaki kontroller yapıldı.

| Veri kümesi | Thread sayıları | Her derleyicide seri referansla uyum |
|---|---|---|
| kucuk | 1, 2, 4, 8, 12 | Her koşuda 6/6 yıldız |
| G1-ffi | 8 | 64/64 yıldız |
| G2-karisik | 8 | 8/8 yıldız |
| G3-uzun | 8 | 1/1 yıldız |

16 uçtan uca koşunun tamamı `--ref` kontrolünü geçti. Periyot veya SR göreli farkı 10⁻⁶, SDE mutlak farkı 10⁻³ sınırının altında kaldı. Bu süreler yerel doğrulama kayıtlarına aittir.

**Z2 – Seri referansla karşılaştırma.** `dynamic,8` ile küçük veri kümesinde ve G3’te 1, 2, 4, 8 ve 16 thread denendi. Her çalıştırmada küçük veri kümesinde 6/6, G3’te 1/1 yıldız seri referansla uyumlu çıktı. G1 ve G2’de 8 thread ve `dynamic,8` ile sırasıyla 64/64 ve 8/8 yıldız uyumluydu. G3’teki dört chunk ayarı da seri referans kontrolünü geçti. Z2 yerel `dynamic,1` ölçümlerinin tümünde `dogru=1` ve süre pozitiftir.

**Z3 – İndirgeme doğrulaması.** [Test](test/z3_indirgeme.c), `kod/bls_paralel_z3.c` içindeki karşılaştırıcıyı ve indirgemeyi `make -C kod bls_paralel_z3 test_z3` ile sınar. Eşit maksimumlar, negatif değerler, tek elemanlı diziler ve elemandan fazla iş parçacığı denendi. Dört veri düzeni, dört uzunluk ve 1, 2, 4, 8, 12 iş parçacığıyla dörder tekrar yapıldı. Her derleyicide 320 koşuda argmax, toplam ve kareler toplamı kontrolleri geçti. `-UNDEBUG` ile assert kontrolleri etkin tutuldu, aynı OpenMP yerleşimi kullanıldı.

**Tablo 7. Geri bulma (D-dogrulama, SDE ≥ 7)**

| Sürüm | S/N 5–10 | S/N 10–15 | S/N 15–25 | Tümü | Yanlış alarm | Süre (s), p = P_fiz |
|---|---|---|---|---|---|---|
| Seri referans | 12/27 | 31/36 | 52/61 | 95/124 | 1/70 | — |
| Paralel (Z4 Task) | 12/27 | 31/36 | 52/61 | 95/124 | 1/70 | 60,203055 |
| Paralel + `--onbin 10` (İ3) | 12/27 | 31/36 | 52/61 | 95/124 | 1/70 | 20,749485 |

[D doğrulama kümesi adayları (CSV)](https://raw.githubusercontent.com/ssenanb/openmp-exoplanet-hunt-grup03/main/sonuc/D_adaylar.csv)

**İ3 – D kümesinde geri bulma.** Binlemesiz Task çıktısı 240 yıldızda seri referansla uyumluydu. Her iki koşulda aynı 95/124 gezegen bulundu (%76,61) ve aynı yıldızda yanlış alarm oluştu (1/70, %1,43).

**Yerel süre karşılaştırması (p = 4).** VMware’de GCC 11.4, `OMP_PLACES=cores` ve `OMP_PROC_BIND=close` ile bir ısınmadan sonraki beş ölçümün medyanı alındı. Binleme nokta sayısını 3.243.214’ten 978.817’ye, süreyi 78,605268 s’den 29,350717 s’ye düşürdü. Kazanç 49,254551 s (%62,66) oldu. Bu ölçüm dört iş parçacığına aittir.

[İ3 deney betiği](test/i3_onbin.py), `make -C kod test_i3_d I3_P=4` ile çalıştırıldı. Yerel `D-0i1tsui6` koşusunun çıktıları `tablo7.csv` ve `fark.csv` dosyalarındadır.

[![Şekil 6. İ3 önceden binleme karşılaştırması](sekil/onizleme/binning_tradeoff.svg)](sekil/binning_tradeoff.pdf)

## 6. Gerçek veri sonucu

**Tablo 8. Dilim sonucu**

| Alan | Sentetik prova | Gerçek sektör |
|---|---|---|
| Grup / sektör | 03 / sentetik | 03 / 61 |
| Dilimdeki TIC sayısı / indirilen / atlanan | 100 / — / 0 | 719 / — / 0 |
| Toplam nokta sayısı | 1.930.039 | 11.206.229 |
| Süre (s), p = P_fiz | 37,734 | 126,447 |
| Güçlü aday sayısı | 58 | 91 |
| Bilinen TOI geri bulma (bulunan / dilimdeki) | 35/39 | 24/30 |
| `yanlis_pozitif_adayi` / `incelenecek` | 12 / 13 | 53 / 18 |

[Sentetik prova adayları (CSV)](https://raw.githubusercontent.com/ssenanb/openmp-exoplanet-hunt-grup03/main/sonuc/prova_grup03.csv) · [Sektör 61 adayları (CSV)](https://raw.githubusercontent.com/ssenanb/openmp-exoplanet-hunt-grup03/main/sonuc/adaylar_grup03_s61.csv)

**Tablo 9. İnceleme formları özeti**

| TIC | Periyot (g) | Derinlik (ppm) | SDE | Bayraklar | Grubun kararı | Diğer grubun kararı |
|---|---|---|---|---|---|---|
| 238785348 | 12,28072 | 14.334,7 | 9,7046 | Yok | [Belirsiz](inceleme/TIC_238785348.md) | Bekleniyor |
| 386262459 | 2,66701 | 13.118,6 | 8,8873 | Yok | [Örten çift yıldız](inceleme/TIC_386262459.md) | Bekleniyor |
| 255590987 | 1,29523 | 18.685,8 | 7,3995 | Yok | [Yıldız değişkenliği olası](inceleme/TIC_255590987.md) | Bekleniyor |
| 813529007 | 4,02857 | 5.589,1 | 7,2704 | Yok | [Belirsiz](inceleme/TIC_813529007.md) | Bekleniyor |

Grup 03’ün [18 ön değerlendirmesinde](inceleme/) 9 aday belirsiz kaldı, 6 adayda aletsel etki veya yıldız değişkenliği, 3 adayda örten çift yıldız olasılığı öne çıktı. Tablo 9 için otomatik bayrak almayan dört örnek seçildi. Bu örnekler eksik gözlemlerin, katalog eşleşmesinin, yıldız değişkenliğinin ve komşu yıldızdan gelen ışığın kararı nasıl etkilediğini gösteriyor.

* **TIC 238785348.** İlk geçiş penceresinde yalnızca bir ölçüm vardı. Katlanmış eğride belirgin bir düşüş seçilemedi ve tek–çift geçiş derinlikleri karşılaştırılamadı.
* **TIC 386262459.** Sekiz düşüşün katlanmış profili V biçimindeydi. BLS periyodu, [TESS Örten Çift Yıldız Kataloğu’ndaki](https://tessebs.villanova.edu/386262459) 2,66723028 günlük değerden yalnızca %0,0082 daha kısaydı.
* **TIC 255590987.** Parlaklık geniş minimumun iki yanında da değişmeye devam etti. Faz 0,5’teki parlaklık artışı da yıldız değişkenliği yorumunu destekledi.
* **TIC 813529007.** Yeterli ölçüm bulunan beş pencerenin tamamında düşüş görüldü. Ancak 2,95″ uzaktaki daha parlak komşu nedeniyle sinyalin hangi yıldızdan geldiği belirlenemedi.

![TIC 238785348 için dört panelli tanı grafiği](inceleme/TIC_238785348.png)

*Şekil 7(a). TIC 238785348 inceleme formundaki tanı grafiği.*

![TIC 386262459 için dört panelli tanı grafiği](inceleme/TIC_386262459.png)

*Şekil 7(b). TIC 386262459 inceleme formundaki tanı grafiği.*

![TIC 255590987 için dört panelli tanı grafiği](inceleme/TIC_255590987.png)

*Şekil 7(c). TIC 255590987 inceleme formundaki tanı grafiği.*

![TIC 813529007 için dört panelli tanı grafiği](inceleme/TIC_813529007.png)

*Şekil 7(d). TIC 813529007 inceleme formundaki tanı grafiği.*

## 7. Tartışma

G2’de deneme sırasını ters çevirdiğimiz iki turda da 512 periyotluk blok daha kısa sürdü. Ortak blok boyutunu bu tekrarlanan kazanca dayanarak seçtik (Şekil 3). G3’te hem blok boyutlarının hem de Z4 yöntemlerinin sıralaması turlar arasında değişti.

İ3’te 10 dakikalık binleme D kümesinde süreyi kısalttı. Her iki koşulda da enjekte edilen 124 sinyalin aynı 95’i bulundu ve aynı yıldızda yanlış alarm oluştu (Tablo 7 ve Şekil 6). Daha kısa geçişler binleme sırasında sığlaşabilir.

Gelecek çalışma olarak önerdiğimiz Z4-C, tahmini iş yüküne ve kullanılabilir iş parçacığı sayısına göre iç içe ve görev tabanlı paralellik arasında çalışma zamanında seçim yapmayı öngörüyor. Bu yaklaşımı sınamak için G3 ölçümleri farklı oturumlarda tekrarlanabilir. 

[Agathos vd., Task-Based Execution of Nested OpenMP Loops, IWOMP 2012, §5](https://paragroup.cs.uoi.gr/publications/files/153iwomp2012.pdf#page=13)

## 8. Görev dağılımı

**Tablo 10. Görev dağılımı**

| Öğrenci (ad, no: ilk 2 ve son 3 hane, ör. 23\*\*\*490) | Üstlendiği adımlar (Z/İ) | Ortak işe katkısı (indirme, prova, inceleme) |
|---|---|---|
| Sena Nur Bakır (23\*\*\*491) | Z1, Z4-A, İ2, İ5 | Z1 ve Z4-A uygulamalarını ve ölçümlerini hazırladı; İ2 için LPT sıralaması ile dinamik dağıtım karşılaştırmasını gerçekleştirdi. |
| Yasin Engin (23\*\*\*510) | Z3, Z4-B, İ3 | Z3’ü GCC ve Clang ile seri referansa karşı doğruladı ve testleri Makefile’a ekledi. Z4-B’de blok boyutlarını denedi ve iç içe paralellikle karşılaştırdı. İ3’te binlemenin süreye ve geri bulmaya etkisini ölçtü. |
| Elharis (23\*\*\*009) | Z2, İ1, İ4 | Z2 kapsamında periyot döngüsünün paralelleştirilmesini, İ1 kapsamında SIMD optimizasyonunu ve İ4 kapsamında paralel detrend uygulamasını gerçekleştirdi. Yerel ortamda farklı iş parçacığı sayılarıyla performans ve doğruluk testlerini yürüttü. Hızlanma, verim ve Karp–Flatt ölçütlerini hesapladı. Z4-A ve Z4-B stratejilerini karşılaştırdı. |

## 9. Hazır kod ve yapay zekâ beyanı

Tüm uygulamalarda başlangıç noktası ödevle verilen `kod/bls_seri.c` dosyasıdır; seri referans değiştirilmemiştir.

* **Gemini desteği:** Z1 (dış paralellik, Makefile, rapor), Z4-A (Z1–Z3 temelli kodlama, rapor), İ2 (kodlama, Makefile, rapor) ve İ5 (yeni kod yazılmadan donanım açıklaması + Z1 öncesi laboratuvar örnekleri incelendi).

* **OpenAI Codex desteği:** Z2 (periyot paralelleştirme, rapor), Z3 (indirgeme testi, Makefile, rapor, analiz), Z4-B (testler, rapor, analiz), İ1 (SIMD, rapor), İ3 (analiz, rapor) ve İ4 (paralel detrend, deney raporlaması).

## 10. Kaynakça

This work includes data collected by the TESS mission. Funding for the TESS mission is provided by NASA's Science Mission Directorate.
* TESS SPOC 2 dakikalık ışık eğrileri, MAST: doi:10.17909/t9-nmc8-f686
* G. R. Ricker vd., "Transiting Exoplanet Survey Satellite (TESS)," JATIS, 1(1), 014003, 2015.
* J. M. Jenkins vd., "The TESS science processing operations center," Proc. SPIE 9913, 2016.

This research has made use of the Exoplanet Follow-up Observation Program (ExoFOP; doi:10.26134/ExoFOP5) website, which is operated by the California Institute of Technology, under contract with the National Aeronautics and Space Administration under the Exoplanet Exploration Program.

**Not:** MAST, TESS teşekkür ve atıf metinlerini Temmuz 2026'da güncellemiştir. Yayın öncesinde güncel metin https://archive.stsci.edu/publishing/data-attributions adresinden kontrol edilmelidir.