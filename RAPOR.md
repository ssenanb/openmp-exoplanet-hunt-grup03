# Ötegezegen Avı: Grup 03 Raporu

| Alan | Değer |
|---|---|
| Grup | 03 |
| Sözcü öğrenci no | 23\*\*\*491 biçiminde |
| Depo | https://github.com/ssenanb/openmp-exoplanet-hunt-grup03 |
| Gerçek veri | Sektör 61, `grup03.lcb` |

## 1. Özet

Bu çalışmada yıldızlar arası iş dağıtımı, periyot taraması, indirgeme ve görev tabanlı arama için OpenMP yaklaşımları incelendi. Z4-B’de ortak kullanım için 512 periyotluk görev blokları seçildi; yerel sekiz iş parçacıklı karşılaştırmada bu ayar G1 ve G2’de öne çıktı, G3’te ise sıralama ölçüm turuna göre değişti. D kümesindeki 124 enjekte gezegenin 95’i geri bulundu (%76,61); 10 dakikalık önceden binleme bu oranı değiştirmedi. G2 için son stratejinin `p = P_fiz` ölçümü ve Sektör 61 dilimindeki güçlü aday sayısı henüz raporlanabilir ölçüm kaydında bulunmadığından, bu iki sonuç burada verilmemiştir.


## 2. Paralelleştirme stratejisi

**Z1 – Dış yıldız döngüsünün paralelleştirilmesi:** `kod/bls_paralel_z1.c` içindeki `hepsini_isle`fonksiyonunun içindeki yıldız döngüsü `#pragma omp parallel for` ile paralelleştirildi. static, dynamic,1 ve guided schedule türleri G1, G2 ve G3 veri setleri üzerinde karşılaştırıldı. 

**Z2 – İç paralellik.** Yıldızlar sırayla işlendi. Her yıldız için `yildiz_ara()` fonksiyonundaki periyot denemeleri `omp parallel` ve `omp for` ile thread’lere dağıtıldı. Her thread, `S` ve `C` tamponlarını paralel bölge içinde bir kez ayırıp kendi denemelerinde yeniden kullandı. Her denemenin puanı `sr[k]` dizisindeki ilgili konuma yazıldı. `schedule(runtime)` üzerinden chunk boyu yeniden derleme yapılmadan değiştirildi.

**Z3 – Toplam ve deterministik argmax indirgemesi.** `kod/bls_paralel_z3.c` içinde düzeltilmiş spektrumun toplamı ve kareler toplamı `reduction(+:top,top2)` ile paralelleştirildi. Argmax için puanı ve periyot indeksini birlikte tutan `EnIyi` yapısı ve `declare reduction(en_iyi:...)` tanımlandı. Birleştirme işleminde büyük puan, puanlar eşitse küçük indeks seçildi; böylece seri sürümün eşitlik kuralı korundu. Thread-özel argmax başlangıç değeri `{-INFINITY, INT_MAX}` olarak belirlendi. İndirgeme döngüsünde `schedule(static)` kullanıldı. Bu aşamada yıldız ve periyot tarama döngüleri seri bırakıldı; yalnızca Z3 uygulandı. Kayan noktalı toplamların işlem sırası değişebileceği için SDE uyumu referans toleranslarıyla denetlendi.

**Z4-A – İç içe paralellik ile birleşik strateji.** G1'de dış yıldız paralelliğinin, G3'te ise iç periyot paralelliğinin öne çıkması ve G2'deki heterojen iş dağılımı dikkate alınarak Z1 (dış döngü), Z2 (iç periyot döngüsü) ve Z3 (indirgeme) adımları `kod/bls_paralel_z4-1.c` içinde birleştirildi. İç içe paralellik için `omp_set_max_active_levels(2)` kullanılarak en fazla iki aktif seviye sınırlandırıldı ve parallel for yapısı seçildi. Böylece hem çok yıldızlı (G1) hem uzun eğrili (G3) hem de dengesiz (G2) girdilerde aşırı abonelik kontrol altında tutularak tek bir ortak strateji kurgulandı.

**Z4-B – Görev tabanlı arama.** Tek bir OpenMP ekibi bütün yıldızları işler. Ekipten bir iş parçacığı (`single`) her yıldız için bir görev (`task`) oluşturur. Her yıldızın periyotları en çok 512 denemelik bloklara ayrılır. `taskloop grainsize(1)` her bloğu ayrı bir görev olarak aynı ekibe verir. Böylece G3’te tek yıldız varken de birden fazla iş parçacığı periyot taramasına katılabilir. Her blok kendi tamponunu kullanır ve puanlarını spektrumun kendisine ayrılan indekslerine yazar. Bütün bloklar bitince spektrum düzeltilir. Son indirgemede eşit puanlı periyotlardan küçük indeksli olan seçilir.

**İ1 – Z2 üzerinde SIMD.** Önce her noktanın faz kutusu `omp simd` ile hesaplandı. Aynı kutuya düşen noktaların toplamı ayrı bir döngüde sırayla güncellendi. Kutu taramasında geçersiz pencerelere sıfır puan verildi ve en yüksek puan `reduction(max:en)` ile bulundu. Kazanan periyodun başlangıç kutusu ve süresi seri sürümün karşılaştırma sırasıyla belirlendi.

**İ2 – Tahmini maliyete göre LPT sıralaması ve dinamik dağıtım.** Tahmini maliyete göre LPT sıralaması ve dinamik dağıtım:** `kod/bls_paralel_i2.c` içindeki `hepsini_isle` fonksiyonunda her yıldız için `n x T` tahmini maliyeti hesaplandı ve orijinal veri dizileri korunarak indeks dizisi üzerinden `qsort` ile azalan sırada (LPT) sıralandı. Yıldız döngüsü `#pragma omp parallel for schedule(dynamic, 1)` ile paralelleştirilerek en maliyetli yıldızların erken başlatılması sağlandı ve elde edilen süreler `dynamic,1` dağıtımıyla karşılaştırıldı.

**İ3 – Önceden binleme.** `kod/bls_paralel_z4_task.c` içindeki `--onbin 10` seçeneğiyle eğilim giderildikten sonra 10 dakikalık aralıklardaki zaman ve akı değerlerinin ortalaması alındı. Böylece özellikle 2 dakikalık ışık eğrilerinde BLS taramasına giren nokta sayısı azaldı. Binlemenin etkisini ayırmak için aynı Task sürümü ve aynı iş parçacığı sayısıyla iki koşul karşılaştırıldı. Seri referans kontrolü yalnızca binleme kapalıyken yapıldı.

**İ4 – Z2 üzerinde paralel detrend.** Her thread, ardışık bir zaman aralığının kayan medyanlarını kendi tamponu ve pencere sınırlarıyla hesapladı. Sonuçlar özgün indekslerine yazıldı. Tüm thread’ler bitince geçerli noktalar zaman sırasına göre sıkıştırıldı.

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

**Z4-B – Blok boyutu ve yöntem seçimi.** Yerel GCC 11.4 deneyinde sekiz iş parçacığıyla 256 ve 512 periyotluk blokları iki turda ters sırayla denedik. G2’de 256’lık blokla tur medyanları 9,732 ve 8,029 s, 512’lik blokla 3,256 ve 2,712 s oldu. G1’de de iki turda 512 öndeydi. G3’te sıralama tura göre değişti. Üç girdi için ortak blok boyutunu 512 seçtik.

Ayrı bir deneyde bu sürümü, her girdi için denenen iç içe paralellik ayarları arasından iki tur ortalaması en kısa olan ayarla karşılaştırdık. Süreler sekiz iş parçacığıyla, her turda bir ısınma ve beş tekrardan alınan iki medyanın ortalamasıdır.

| Yerel karşılaştırma (s) | G1 | G2 | G3 |
|---|---:|---:|---:|
| Görev tabanlı, 512 periyot/blok | 2,101 | 3,692 | 1,898 |
| İç içe paralellik | 2,151 | 4,050 | 2,145 |

[Ölçüm özeti (CSV)](sonuc/yerel-olcumler/z4_karsilastirma.csv)

Görev tabanlı sürümü seçmemizde en belirgin farkı G2 oluşturdu. G3’te iki yöntem birbirine yakındı ve önde olan yöntem turlar arasında değişti. Deney kayıtları sırasıyla `z4-esit-651IUHyV/sonuclar.csv` ve `nested-tarama-xyZWF3zw/sureler.csv` dosyalarındadır.

[![Şekil 3. Z4 yöntem ve periyot blok boyutu seçimi](sekil/onizleme/z4_strategy_selection.svg)](sekil/z4_strategy_selection.pdf)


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

[Ölçüm özeti (CSV)](sonuc/yerel-olcumler/tablo2_sureler.csv)

**Tablo 2.1** incelendiğinde, tüm stratejiler `P_fiz = 8` seviyesine kadar belirgin hızlanma sağlarken `P_mant = 16`'da kazanım doyuma ulaşmaktadır. Dengeli iş yükü nedeniyle en iyi sonuçlar dış paralellikte (static 1.867 s, dynamic,1 1.879 s) elde edilmiş; periyot düzeyindeki iç paralellik ise tekrarlı paralel bölge ve indirgeme ek yükü yüzünden en yavaş yöntem olmuştur. Son strateji (Z4), G1 üzerinde dış paralelliğe oldukça yakın bir performans  sergilemiştir.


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

[Ölçüm özeti (CSV)](sonuc/yerel-olcumler/tablo2_sureler.csv)

**Tablo 2.2** incelendiğinde, ağır ve hafif yıldızların bir arada bulunduğu bu veri setinde dış paralellik `P_fiz = 8` sonrasında doyuma ulaşıp yavaşlamaktadır. Periyot düzeyindeki iç paralellik uzun yıldızları bölerek süreyi `P_mant = 16`'da 3.844 s'ye indirirken, en iyi performans dış ve iç paralelliği birlikte kullanan son strateji (Z4) ile elde edilmiştir.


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

[Ölçüm özeti (CSV)](sonuc/yerel-olcumler/tablo2_sureler.csv)

**Tablo 2.3** incelendiğinde, az sayıda fakat aşırı uzun ışık eğrisinden oluşan bu veri setinde dış paralellik çekirdekleri besleyemediği için ölçeklenememektedir (`P_mant = 16`'da `static 15.435 s`, `dynamic,1 11.343 s`). Buna karşın periyot düzeyindeki iç paralellik uzun taramaları parçalayarak süreyi`P_mant = 16`'da 1.932 s'ye çekerken, en yüksek hızlanma son strateji (Z4) ile elde edilmiştir.

[![Şekil 4. G1, G2 ve G3 hızlanması](sekil/onizleme/scalability.svg)](sekil/scalability.pdf)


**Tablo 3. Hızlanma S = T_seri / T_p ve verim E = S / p, p = P_fiz**

| Girdi | Dış dyn.: S | Dış dyn.: E | İç: S | İç: E | Son strateji: S | Son strateji: E |
|---|---|---|---|---|---|---|
| G1-ffi | 5.061 | 0.633 | 3.878 | 0.485 | 4.717 | 0.590 |
| G2-karisik | 2.157 | 0.270 | 4.260 | 0.533 | 4.639 | 0.580 |
| G3-uzun | 1.097 | 0.137 | 4.827 | 0.603 | 4.779 | 0.597 |

[Ölçüm özeti (CSV)](sonuc/yerel-olcumler/tablo3_hizlanma_verim.csv)

**Tablo 3** incelendiğinde, `G1-ffi` girdisinde dengeli iş yükü sayesinde dış dinamik paralellik ($S = 5.061$, $E = 0.633$) ve son strateji ($S = 4.717$, $E = 0.590$) öne çıkarken, `G2-karisik` ($S = 4.639$, $E = 0.580$) ve `G3-uzun` ($S = 4.779$, $E = 0.597$) girdilerinde dış paralellik iş yükü dengesizliği veya yetersiz dış paralellik nedeniyle doyuma ulaşmakta, iç paralellik ve son strateji kazancı taşımaktadır. Tüm girdilerde verimliliğin ~0.58–0.63 bandında sınırlanması ise senkronizasyon/bariyer ek yükü, önbellek çekişmesi ve kritik iş süresi kaynaklı olduğu düşünülmektedir.   


**Tablo 4. Verim hızı, p = P_fiz, son strateji.** "Katlama hızı" = Σ (n_kullanilan × n_periyot) / süre; çıktı CSV'sinden hesaplanmaktadır.

| Girdi | yıldız/s | katlama hızı (10⁹ nokta·periyot/s) |
|---|---|---|
| G1-ffi | 30.457 | 0.629 |
| G2-karisik | 2.167 | 1.393 |
| G3-uzun | 0.527 | 1.481 |

[Ölçüm özeti (CSV)](sonuc/yerel-olcumler/tablo4_verim_hizi.csv)

**Tablo 5. Karp–Flatt deneysel seri payı e = (1/S − 1/p) / (1 − 1/p)**

| p | G2, son strateji: e | G3, iç: e | G3, iç + paralel detrend (İ4): e |
|---|---|---|---|
| 2 | 0.2264 | 0.1456 | -0.1504 |
| 4 | 0.1392 | 0.0716 | 0.0640 |
| 8 | 0.1035 | 0.0939 | 0.0618 |
| P_fiz = 8 | 0.1035 | 0.0939 | 0.0618 |

[Ölçüm özeti (CSV)](sonuc/yerel-olcumler/tablo5_karp_flatt.csv)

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

[Ölçüm özeti (CSV)](sonuc/yerel-olcumler/tablo6_strateji.csv)

Tablo 5 ve 6’daki iç paralellik sonuçları yerel GCC ölçümleridir (`dynamic,1`, P_fiz = 8). Dış paralellik satırları farklı bir makinede ölçüldü. G3 seri medyanı 7.692556 s ile hesaplanan Karp–Flatt değeri 8 thread’de İ4 ile 0.1866 düzeyinden 0.1454 düzeyine indi. Bu değer senkronizasyon ve yük dengesizliğini de içerir.

Süreler, İ1 ve İ4 ayrı kaynak dosyalarına taşınmadan önce Z2 üzerinde ayrı ayrı ölçüldü. G3’te 8 thread ile GCC medyanı paralel detrend uygulandığında 2.217 s’den 1.940 s’ye düştü. Clang ile aynı karşılaştırmada 2.256 s ve 1.745 s ölçüldü.

İ1 için Clang ile 8 thread’de G1, G2 ve G3 süreleri sırasıyla 2.421 s, 3.423 s ve 1.544 s oldu. İ1 derlemesinde `-fno-trapping-math` kullanıldı. GCC’nin `-fopt-info-vec` çıktısında faz indeksi ve kutu puanı döngüleri şöyle görünüyor.

```text
kod/bls_paralel_i1.c:217:34: optimized: loop vectorized using 32 byte vectors
kod/bls_paralel_i1.c:237:32: optimized: loop vectorized using 32 byte vectors
```
**Tablo 3** incelendiğinde, `G1-ffi` girdisinde dengeli ve çok sayıda yıldız bulunması nedeniyle `dynamic,1` en iyi sonucu verirken `G2-karisik` `static` ve `dynamic,1` yakın seyretmiştir. `guided` büyük blok başlangıçları yüzünden geride kalmıştır. `G3-uzun`'da ise az sayıdaki uzun yıldız dış paralelliği doyuramadığından `static` en hızlı seçenek olmuştur. Tüm girdilerde `LPT + dynamic,1` sıralama maliyeti ve ağır yıldızların eşzamanlı bellek çekişmesi nedeniyle `dynamic,1`'in gerisinde kalmıştır.


**İ5 – Donanım ve İş Parçacığı Yerleştirme Değerlendirmesi.**  Ana test bilgisayarında bu yapı yer almasa da ekip üyelerinden birinin yerel makinesinde yapılan ek denemelerde gözlemlenen $P_{\text{fiz}} = 14$ $P_{\text{fiz}} = 14$ fiziksel ve $P_{\text{mant}} = 20$ mantıksal çekirdek yapısı (6 P-core/12 thread + 8 E-core hibrit mimari), zamanlama stratejilerinin davranışını doğrudan etkilemektedir. `OMP_PLACES=cores` iş parçacıklarını fiziksel çekirdeklere ayırarak çekirdek içi kaynak çekişmesini önlerken, threads seçeneği P-core üzerindeki mantıksal iş parçacıklarının aynı yürütme birimlerini paylaşmasına yol açar. `OMP_PROC_BIND=close` önbellek yerelliğini korurken, spread iş parçacıklarını çekirdek kümelerine yayarak düşük p değerlerinde dahi bazı iş parçacıklarının yavaş E-core'lara düşmesine neden olabilir. P-core ve E-core arasındaki bu hız farkı nedeniyle schedule(static) eşit iş bölümü yaptığında hızlı P-core'lar bariyerde yavaş E-core'ları bekler (p=20 static koşularında G1 için 2.557 s, G2 için 12.277 s sıçraması); schedule(dynamic, 1) ise işi boşalan çekirdeğe dinamik atayarak hızlı P-core'ların daha fazla iş üstlenmesini sağlar ve çekirdek hızı asimetrisini dengeler (0.689 s ve 6.317 s).


## 5. Doğruluk ve geri bulma

**Z3 – Yerel doğrulama.** Yalnızca Z3'ün uygulandığı sürüm, Linux/VMware ortamında GCC 11.4.0 ve Clang 14 ile, `-O3 -march=native -fopenmp -Wall -Wextra` bayrakları kullanılarak derlendi. `OMP_PLACES=cores` ve `OMP_PROC_BIND=close` ile aşağıdaki kontroller her iki derleyicide gerçekleştirildi:

| Veri kümesi | Thread sayıları | Her derleyicide seri referansla uyum |
|---|---|---|
| kucuk | 1, 2, 4, 8, 12 | Her koşuda 6/6 yıldız |
| G1-ffi | 8 | 64/64 yıldız |
| G2-karisik | 8 | 8/8 yıldız |
| G3-uzun | 8 | 1/1 yıldız |

Toplam 16 uçtan uca koşunun tamamı programın `--ref` kontrolünü geçti. Bu kontrol, periyodun göreli farkının veya SR'nin göreli farkının `10⁻⁶` değerinden küçük, SDE'nin mutlak farkının ise `10⁻³` değerinden küçük olmasını gerektirir. Bu koşulardaki süreler yalnızca yerel doğrulama kayıtlarına aittir.

**Z2 – Seri referansla karşılaştırma.** `dynamic,8` ile küçük veri kümesinde ve G3’te 1, 2, 4, 8 ve 16 thread denendi. Her çalıştırmada küçük veri kümesinde 6/6, G3’te 1/1 yıldız seri referansla uyumlu çıktı. G1 ve G2’de 8 thread ve `dynamic,8` ile sırasıyla 64/64 ve 8/8 yıldız uyumluydu. G3’teki dört chunk ayarı da seri referans kontrolünü geçti. Z2 yerel `dynamic,1` ölçümlerinin tümünde `dogru=1` ve süre pozitiftir.

**Z3 – İndirgeme doğrulaması.** [Test kodu](test/z3_indirgeme.c), üretim dosyası `kod/bls_paralel_z3.c` içindeki karşılaştırıcıyı ve kullanıcı tanımlı indirgemeyi doğrudan kullanır. `make -C kod bls_paralel_z3 test_z3` komutuyla derleme ve test gerçekleştirildi. Eşit maksimumlar, negatif değerler, tek elemanlı diziler ve eleman sayısından fazla thread bulunması sınandı. Dört veri düzeni, dört dizi uzunluğu ve 1, 2, 4, 8, 12 thread ile dörder tekrar olmak üzere her derleyicide 320 paralel koşuda argmax, toplam ve kareler toplamı kontrolleri geçti. Test hedefinde `-UNDEBUG` ile assert kontrolleri etkin tutuldu; `OMP_PLACES=cores` ve `OMP_PROC_BIND=close` kullanıldı. Bu kontroller, uçtan uca seri referans karşılaştırmasının, D kümesi geri bulma değerlendirmesinin veya performans ölçümlerinin yerine geçmez.

**Tablo 7. Geri bulma (D-dogrulama, SDE ≥ 7)**

| Sürüm | S/N 5–10 | S/N 10–15 | S/N 15–25 | Tümü | Yanlış alarm | Süre (s), p = P_fiz |
|---|---|---|---|---|---|---|
| Seri referans | 12/27 | 31/36 | 52/61 | 95/124 | 1/70 | — |
| Paralel (Z4 Task) | 12/27 | 31/36 | 52/61 | 95/124 | 1/70 | 60,203055 |
| Paralel + `--onbin 10` (İ3) | 12/27 | 31/36 | 52/61 | 95/124 | 1/70 | 20,749485 |

[Ölçüm özeti (CSV)](sonuc/yerel-olcumler/tablo7_dogruluk.csv)

**İ3 – D kümesinde geri bulma.** Binlemesiz Task çıktısı 240 yıldızın tamamında seri referansla uyumluydu. Enjekte edilen 124 gezegenin aynı 95’i her iki paralel koşulda da bulundu (%76,61). Binleme sonrasında geri bulma oranı 0,00 yüzde puan değişti. Her iki koşulda da 70 sinyalsiz yıldız arasındaki tek yanlış alarm aynı yıldıza aitti (%1,43).

**Yerel süre karşılaştırması (p = 4).** GCC 11.4 ve VMware ortamında, `OMP_PLACES=cores` ve `OMP_PROC_BIND=close` ile bir ısınmadan sonraki beş ölçümün medyanı alındı. Binleme ile kullanılan nokta sayısı 3.243.214’ten 978.817’ye, hesap süresi 78,605268 s’den 29,350717 s’ye düştü. Aynı ekipte 49,254551 s (%62,66) tasarruf sağlandı. Bu kazanç işlenen veri miktarındaki azalmayı yansıtır. Tablo 7’nin son sütunu için `p = P_fiz` ölçümü henüz alınmadı.

[İ3 deney betiği](test/i3_onbin.py) yerel `D-0i1tsui6` koşusunda `make -C kod test_i3_d I3_P=4` komutuyla çalıştırıldı. `tablo7.csv` ve `fark.csv` dosyaları koşunun sonuçlarını içerir.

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

[Ölçüm özeti (CSV)](sonuc/yerel-olcumler/tablo8_gercek_veri.csv)

**Tablo 9. İnceleme formları özeti**

| TIC | Periyot (g) | Derinlik (ppm) | SDE | Bayraklar | Grubun kararı | Diğer grubun kararı |
|---|---|---|---|---|---|---|
| 238785348 | 12,28072 | 14.334,7 | 9,7046 | | | |
| 386262459 | 2,66701 | 13.118,6 | 8,8873 | | | |

Gerçek veri ve öne çıkan aday değerlendirmesi yapıldığında, Grup 03 / Sektör 61 gerçek veri diliminde analiz p = P_fiz ayarında 126,447 s sürmüş; 30 bilinen TOI'nin 24'ü (%80) geri bulunarak sentetik provadaki yüksek duyarlılık gerçek veride de korunmuştur. Tespit edilen 91 güçlü aday içinden 53'ü `yanlis_pozitif_adayi`, 18'i `incelenecek` olarak sınıflandırılmıştır. İnceleme formlarında öne çıkan iki aday:

* **TIC 238785348 (P = 12,28072 g, derinlik 14.334,7 ppm, SDE = 9,7046)**: Yüksek SDE ve belirgin geçiş derinliği nedeniyle güçlü bir sinyal sunmaktadır ancak ~%1,4'lük derinlik büyük bir gölgeleyiciye/yıldız çiftine de işaret edebileceğinden kesin gezegen kararı öncesinde inceleme formundaki ek bayrak ve şekil kontrolleri dikkate alınmalıdır.

* **TIC 386262459 (P = 2,66701 g, derinlik 13.118,6 ppm, SDE = 8,8873)**: Kısa periyotlu ve yüksek derinlikli düzenli bir sinyal üretmektedir. Benzer şekilde geçiş profili ve gürültü/ikincil tutulma bayrakları üzerinden yanlış pozitif olasılığı değerlendirilerek nihai karar gerekçelendirilmiştir.


![Şekil 7. Sektör 61 adaylarının geçiş çevresi](sekil/candidate_diagnostics.png)

## 7. Tartışma

-

## 8. Görev dağılımı

**Tablo 10. Görev dağılımı**

| Öğrenci (ad, no: ilk 2 ve son 3 hane, ör. 23\*\*\*490) | Üstlendiği adımlar (Z/İ) | Ortak işe katkısı (indirme, prova, inceleme) |
|---|---|---|
| Sena Nur Bakır (23\*\*\*491) | Z1, Z4-A, İ2, İ5 | Z1 ve Z4-A uygulamalarını ve ölçümlerini hazırladı; İ2 için LPT sıralaması ile dinamik dağıtım karşılaştırmasını gerçekleştirdi. |
| Yasin Engin (23\*\*\*510) | Z3’te toplam ve deterministik argmax indirgemesi, Z4-B’de görev tabanlı periyot araması, İ3’te ışık eğrilerinin önceden binlenmesi | Z3 uygulamasını GCC ve Clang ile seri referansa karşı doğruladı, testleri Makefile üzerinden çalıştırılabilir hâle getirdi. Z4-B’de farklı periyot blok boyutlarını deneyip görev tabanlı sürümü iç içe paralel sürümle karşılaştırdı. İ3’te binlemenin çalışma süresine ve D kümesindeki geri bulma oranına etkisini ölçtü. |
| Elharis (23\*\*\*009) | Z2, İ1, İ4 | Z2 kapsamında periyot döngüsünün paralelleştirilmesini, İ1 kapsamında SIMD optimizasyonunu ve İ4 kapsamında paralel detrend uygulamasını gerçekleştirdi. Yerel ortamda farklı iş parçacığı sayılarıyla performans ve doğruluk testlerini yürüttü. Hızlanma, verim ve Karp–Flatt ölçütlerini hesapladı. Z4-A ve Z4-B stratejilerini karşılaştırdı. |

## 9. Hazır kod ve yapay zekâ beyanı

Tüm uygulamalarda başlangıç noktası ödevle verilen `kod/bls_seri.c` dosyasıdır; seri referans değiştirilmemiştir.

**Z1.** Uygulama öncesinde laboratuvarda paylaşılan örnek kodlar incelendi. Z1 dış paralellik kodlarının, ilgili Makefile hedeflerinin ve rapor açıklamalarının hazırlanmasında Gemini desteği alındı.

**Z2.** Periyot döngüsünün paralelleştirilmesi ve bu adıma ilişkin rapor açıklamasının hazırlanmasında OpenAI Codex desteği kullanıldı.

**Z3.** Toplam ve deterministik argmax indirgemesinin geliştirilmesi, indirgeme testinin ve Makefile hedeflerinin hazırlanması, test sonuçlarının incelenmesi ve rapor açıklamasında OpenAI Codex desteği kullanıldı.

**Z4-A.** İç içe `parallel for` uygulamasının kodlanması ve rapor metninin hazırlanmasında Gemini desteği kullanıldı. Geliştirme sırasında Z1, Z2 ve Z3 uygulamalarındaki paralellik ve indirgeme yapıları temel alındı. Kodlama ve rapor metinlerinin oluşturulmasında Gemini desteği kullanıldı.

**Z4-B.** Görev tabanlı periyot aramasının geliştirilmesi, testlerin hazırlanması, test sonuçlarının incelenmesi ve rapor açıklamasında OpenAI Codex desteği kullanıldı.

**İ1.** SIMD taramasının geliştirilmesi ve rapor açıklamasında OpenAI Codex desteği kullanıldı.

**İ2.** LPT maliyet sıralaması ile `schedule(dynamic,1)` karşılaştırmasının kodlanması, Makefile hedefinin güncellenmesi ve rapor açıklamasında Gemini desteği kullanıldı.

**İ3.** Önceden binleme seçeneğinin geliştirilmesi, testlerin hazırlanması, sonuçların incelenmesi ve rapor açıklamasında OpenAI Codex desteği kullanıldı.

**İ4.** Paralel detrend uygulamasının geliştirilmesi ve ilgili deneylerin raporlanmasında OpenAI Codex desteği kullanıldı.

**İ5.** Yeni kod yazılmadı. Donanım ve iş parçacığı yerleşimi açıklamasının düzenlenmesinde, deneye hazırlık sırasında edinilen bilgi ve deneyim temel alınarak Gemini desteği kullanıldı.
