# Ötegezegen Avı: Grup NN Raporu

> Bu dosya bir şablondur. Köşeli parantez içindeki açıklamalar silinip yerine grubun metni yazılmalıdır. Tablolar dışındaki metin toplamda en çok 1500 kelime olmalıdır. Şekiller `sekil/` klasörüne konmalı ve rapora `![Şekil 1](sekil/...)` biçiminde eklenmelidir.

| Alan | Değer |
|---|---|
| Grup | 03 |
| Sözcü öğrenci no | 23\*\*\*491 biçiminde |
| Depo | https://github.com/kullanici/openmp-exoplanet-hunt-grupNN |
| Gerçek veri | Sektör 61, `grupNN.lcb` |

## 1. Özet

[3–5 cümle: seçilen son strateji, G2'de p = P_fiz için elde edilen hızlanma, D kümesindeki geri bulma oranı ve dilimde bulunan güçlü aday sayısı.]

## 2. Paralelleştirme stratejisi

**Z2 – İç paralellik.** Yıldızlar sırayla işlendi. Her yıldız için `yildiz_ara()` fonksiyonundaki periyot denemeleri `omp parallel` ve `omp for` ile thread’lere dağıtıldı. Her thread, `S` ve `C` tamponlarını paralel bölge içinde bir kez ayırıp kendi denemelerinde yeniden kullandı. Her denemenin puanı `sr[k]` dizisindeki ilgili konuma yazıldı. `schedule(runtime)` üzerinden chunk boyu yeniden derleme yapılmadan değiştirildi.

**İ1 – Z2 üzerinde SIMD.** Önce her noktanın faz kutusu `omp simd` ile hesaplandı. Aynı kutuya düşen noktaların toplamı ayrı bir döngüde sırayla güncellendi. Kutu taramasında geçersiz pencerelere sıfır puan verildi ve en yüksek puan `reduction(max:en)` ile bulundu. Kazanan periyodun başlangıç kutusu ve süresi seri sürümün karşılaştırma sırasıyla belirlendi.

**İ3 – Önceden binleme.** `kod/bls_paralel_z4_task.c` içindeki `--onbin 10` seçeneğiyle eğilim giderildikten sonra 10 dakikalık aralıklardaki zaman ve akı değerlerinin ortalaması alındı. Böylece özellikle 2 dakikalık ışık eğrilerinde BLS taramasına giren nokta sayısı azaldı. Binlemenin etkisini ayırmak için aynı Task sürümü ve aynı iş parçacığı sayısıyla iki koşul karşılaştırıldı. Seri referans kontrolü yalnızca binleme kapalıyken yapıldı.

**İ4 – Z2 üzerinde paralel detrend.** Her thread, ardışık bir zaman aralığının kayan medyanlarını kendi tamponu ve pencere sınırlarıyla hesapladı. Sonuçlar özgün indekslerine yazıldı. Tüm thread’ler bitince geçerli noktalar zaman sırasına göre sıkıştırıldı.

**Z3 – Toplam ve deterministik argmax indirgemesi.** `kod/bls_paralel_z3.c` içinde düzeltilmiş spektrumun toplamı ve kareler toplamı `reduction(+:top,top2)` ile paralelleştirildi. Argmax için puanı ve periyot indeksini birlikte tutan `EnIyi` yapısı ve `declare reduction(en_iyi:...)` tanımlandı. Birleştirme işleminde büyük puan, puanlar eşitse küçük indeks seçildi; böylece seri sürümün eşitlik kuralı korundu. Thread-özel argmax başlangıç değeri `{-INFINITY, INT_MAX}` olarak belirlendi. İndirgeme döngüsünde `schedule(static)` kullanıldı. Bu aşamada yıldız ve periyot tarama döngüleri seri bırakıldı; yalnızca Z3 uygulandı. Kayan noktalı toplamların işlem sırası değişebileceği için SDE uyumu referans toleranslarıyla denetlendi.

**Z4-B – Görev tabanlı BLS taraması.** Bir OpenMP ekibi oluşturulur. Ekipten bir iş parçacığı (`single`) her yıldız için bir görev (`task`) üretir. Yıldızın ışık eğrisi hazırlandığında `taskloop grainsize(1)`, denenecek periyotları en çok 512 periyotluk bloklar hâlinde aynı ekibe dağıtır. Böylece G3’te tek yıldız olsa bile 51.172 periyodu 100 görev paylaşır. Her blok kendi çalışma tamponunu kullanır ve spektrumun yalnızca kendisine ayrılan bölümünü yazar. Bütün bloklar bitince spektrum düzeltilir. İkinci bir `taskloop`, toplamları ve en yüksek puanın indeksini Z3’teki eşitlik kuralıyla birleştirir. Bu son döngünün görev büyüklüğü ayrı bir ayardır (`grainsize(256)`). [Z4-B kaynak kodu](kod/bls_paralel_z4_task.c)

[Z1, Z4-A ve uygulanan diğer ileri adımlar burada açıklanacaktır.]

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

**Z3 – İndirgeme süresi.** 14 Aralık tarihli grup ölçümlerinde (Grup03.pdf, “İş dağıtımı ve SIMD”, GCC, sekiz iş parçacığı) Z3 sürümünün toplam hesap süresi G1’de 9,935 s, G2’de 14,445 s ve G3’te 11,463 s oldu. Bu sürümde yalnızca spektrumun son indirgemesi paraleldir. Süreler yıldız ve periyot taramasını da kapsar.

**Z4-B – Blok boyutu ve karşılaştırma.** Son yerel deneyde görev başına 512 periyot kullanıldı (VMware, GCC 11.4, sekiz iş parçacığı, `cores/close`). Her turda bir ısınmadan sonraki beş ölçümün medyanı alındı. İkinci turda çalıştırma sırası tersine çevrildi. Aşağıdaki süreler iki medyanın ortalamasıdır. Her girdide Task sürümü, taramada denenip iki turda doğrulanan en hızlı iç içe paralellik ayarıyla karşılaştırıldı.

| Girdi | Z4-B Task (s) | Z4-A Nested (s) | Nested dış × iç ekip, eşik ve zamanlama |
|---|---:|---:|---|
| G1 – 64 kısa yıldız | 1,622 | 1,672 | 8 × 1, 16.888, `static` |
| G2 – 8 karma yıldız | 2,840 | 3,495 | 1 × 8, 16.888, `dynamic,1` |
| G3 – 1 uzun yıldız | 1,582 | 1,600 | 1 × 8, 256, `dynamic,1` |

Üç girdiye eşit ağırlık verildiğinde toplam süre Task ile 6,043 s, Nested ile 6,767 s oldu. 0,723 s farkın 0,655 s’si G2’den geldi. G3’te daha hızlı yöntem turdan tura değişti. Bu nedenle 512 seçiminin en güçlü dayanağı bu ortamda karma yükte görülen kazançtır. Ölçüm kaydı: `nested-tarama-xyZWF3zw/sureler.csv`, tur 1 ve 2.

**Tablo 2. Süre (s), girdi: ______ , derleyici: ______** (G1, G2, G3 için ayrı tablo)


**Tablo 2.1. Süre (s): T_seri = 6.139, girdi: G1-ffi.lcb , derleyici: gcc-13.3** (G1)

| p | Seri | Dış, `static` | Dış, `dynamic,1` | İç (periyot) | Son strateji (Z4) |
|---|---|---|---|---|---|
| 1 | 6.139 | 6.060 | 6.120 | | |
| 2 | | 3.321 | 3.383 | | |
| 4 | | 1.922 | 1.959 | | |
| 8 | | 1.366 | 1.160 | | |
| 16 | | 0.807 | 0.775 | | |
| P_fiz = 14| | 0.905 | 0.788 | | |
| P_mant = 20 | | 2.557 | 0.689 | | |

**Tablo 2.2. Süre (s): T_seri = 9.225, girdi: G2-karisik.lcb, derleyici: gcc-13.3** (G2)

| p | Seri | Dış, `static` | Dış, `dynamic,1` | İç (periyot) | Son strateji (Z4) |
|---|---|---|---|---|---|
| 1 | 9.225 | 9.176 | 9.197 | | |
| 2 | | 8.099 | 6.148 | | |
| 4 | | 5.787 | 5.356 | | |
| 8 | | 5.458 | 4.860 | | |
| 16 | | 5.596 | 5.447 | | |
| P_fiz = 14 | | 5.484 | 5.614 | | |
| P_mant = 20| | 12.277 | 6.317 | | |

**Tablo 2.3. Süre (s): T_seri = 10.259, girdi: G3-uzun.lcb , derleyici: gcc-13.3** (G3)

| p | Seri | Dış, `static` | Dış, `dynamic,1` | İç (periyot) | Son strateji (Z4) |
|---|---|---|---|---|---|
| 1 | 10.259 | 9.856 | 9.031 | | |
| 2 | | 9.861 | 9.905 | | |
| 4 | | 9.863 | 9.807 | | |
| 8 | | 9.809 | 9.958 | | |
| 16 | | 9.863 | 11.000| | |
| P_fiz = 14 | | 9.816 | 12.061 | | |
| P_mant = 20 | | 9.866| 11.027 | | |

**Tablo 3. Hızlanma S = T_seri / T_p ve verim E = S / p, p = P_fiz**

| Girdi | Dış dyn.: S | Dış dyn.: E | İç: S | İç: E | Son strateji: S | Son strateji: E |
|---|---|---|---|---|---|---|
| G1-ffi | 7.79 | 0.56 | | | | |
| G2-karisik | 1.64 | 0.12 | | | | |
| G3-uzun | 0.85 | 0.06| | | | |

**Tablo 4. Verim hızı, p = P_fiz, son strateji.** "Katlama hızı" = Σ (n_kullanilan × n_periyot) / süre; çıktı CSV'sinden hesaplanmaktadır.

| Girdi | yıldız/s | katlama hızı (10⁹ nokta·periyot/s) |
|---|---|---|
| G1-ffi | | |
| G2-karisik | | |
| G3-uzun | | |

**Tablo 5. Karp–Flatt deneysel seri payı e = (1/S − 1/p) / (1 − 1/p)**

| p | G2, son strateji: e | G3, iç: e | G3, iç + paralel detrend (İ4): e |
|---|---|---|---|
| 2 | | 0.3586 | 0.3451 |
| 4 | | 0.1721 | 0.1917 |
| 8 | | 0.1866 | 0.1454 |
| P_fiz | | 0.1866 | 0.1454 |

**Tablo 6. Schedule ve strateji karşılaştırması, p = P_fiz, süre (s)**

| Strateji | G1-ffi | G2-karisik | G3-uzun |
|---|---|---|---|
| Dış, `static` | 0.905 | 5.484 | |
| Dış, `dynamic,1` | 0.788 | 5.614 | |
| Dış, `guided` | 0.887 | 6.675 | |
| Dış, LPT + `dynamic,1` (İ2) | | | |
| İç, chunk = 1 | 2.666 | 4.124 | 2.217 |
| Dış, `static` | 0.905 | 5.484 | 9.816 |
| Dış, `dynamic,1` | 0.788 | 5.614 | 12.061 |
| Dış, `guided` | 0.887 | 6.675 | 11.410 |
| Dış, LPT + `dynamic,1` (İ2) | 1.473 | 10.208 | 11.206 |
| İç, chunk = ____ | | | |
| İç içe / task + taskloop (Z4) | | | |
| İç + `simd` (İ1) | 1.139 | 3.110 | 1.604 |

Tablo 5 ve 6’daki iç paralellik sonuçları yerel GCC ölçümleridir (`dynamic,1`, P_fiz = 8). Dış paralellik satırları farklı bir makinede ölçüldü. G3 seri medyanı 7.692556 s ile hesaplanan Karp–Flatt değeri 8 thread’de İ4 ile 0.1866 düzeyinden 0.1454 düzeyine indi. Bu değer senkronizasyon ve yük dengesizliğini de içerir.

Süreler, İ1 ve İ4 ayrı kaynak dosyalarına taşınmadan önce Z2 üzerinde ayrı ayrı ölçüldü. G3’te 8 thread ile GCC medyanı paralel detrend uygulandığında 2.217 s’den 1.940 s’ye düştü. Clang ile aynı karşılaştırmada 2.256 s ve 1.745 s ölçüldü.

İ1 için Clang ile 8 thread’de G1, G2 ve G3 süreleri sırasıyla 2.421 s, 3.423 s ve 1.544 s oldu. İ1 derlemesinde `-fno-trapping-math` kullanıldı. GCC’nin `-fopt-info-vec` çıktısında faz indeksi ve kutu puanı döngüleri şöyle görünüyor.

```text
kod/bls_paralel_i1.c:217:34: optimized: loop vectorized using 32 byte vectors
kod/bls_paralel_i1.c:237:32: optimized: loop vectorized using 32 byte vectors
```

## 5. Doğruluk ve geri bulma

**Z3 – Yerel doğrulama.** Yalnızca Z3'ün uygulandığı sürüm, Linux/VMware ortamında GCC 11.4.0 ve Clang 14 ile, `-O3 -march=native -fopenmp -Wall -Wextra` bayrakları kullanılarak derlendi. `OMP_PLACES=cores` ve `OMP_PROC_BIND=close` ile aşağıdaki kontroller her iki derleyicide gerçekleştirildi:

| Veri kümesi | Thread sayıları | Her derleyicide seri referansla uyum |
|---|---|---|
| kucuk | 1, 2, 4, 8, 12 | Her koşuda 6/6 yıldız |
| G1-ffi | 8 | 64/64 yıldız |
| G2-karisik | 8 | 8/8 yıldız |
| G3-uzun | 8 | 1/1 yıldız |

Toplam 16 uçtan uca koşunun tamamı programın `--ref` kontrolünü geçti. Bu kontrol, periyodun göreli farkının veya SR'nin göreli farkının `10⁻⁶` değerinden küçük, SDE'nin mutlak farkının ise `10⁻³` değerinden küçük olmasını gerektirir. Ayrıca kullanıcı tanımlı indirgeme; eşit maksimumlar, negatif değerler, tek elemanlı diziler ve eleman sayısından fazla thread bulunması durumlarında sınandı. Dört veri düzeni, dört dizi uzunluğu ve beş thread sayısı, dört tekrar ile her derleyicide 320 paralel koşuda kontrol edildi; tüm argmax ve toplam kontrolleri geçti. Bu testler, D kümesindeki geri bulma değerlendirmesinin yerine geçmez.

[Z3 indirgeme testi](test/z3_indirgeme.c) üretim kodundaki karşılaştırıcıyı doğrudan sınar. Depo kökünden `make -C kod test_z3` ile çalıştırılır.

**Z2 – Seri referansla karşılaştırma.** `dynamic,8` ile küçük veri kümesinde ve G3’te 1, 2, 4, 8 ve 16 thread denendi. Her çalıştırmada küçük veri kümesinde 6/6, G3’te 1/1 yıldız seri referansla uyumlu çıktı. G1 ve G2’de 8 thread ve `dynamic,8` ile sırasıyla 64/64 ve 8/8 yıldız uyumluydu. G3’teki dört chunk ayarı da seri referans kontrolünü geçti. Z2 yerel `dynamic,1` ölçümlerinin tümünde `dogru=1` ve süre pozitiftir.

**Z4-B – Görev dağılımının doğrulanması.** 256 periyotluk önceki sürüm, küçük paket, G1, G2, G3, TIC 757030 ve D kümesinde toplam 27 koşuda seri referansla uyuştu. Son 512 periyotluk sürümün G1, G2 ve G3 karşılaştırmalarında da her iki turda doğruluk kontrolü geçti. [Test koşulları ve yeniden çalıştırma komutları](sonuc/z4-task/README.md)

**Tablo 7. Geri bulma (D-dogrulama, SDE ≥ 7)**

| Sürüm | S/N 5–10 | S/N 10–15 | S/N 15–25 | Tümü | Yanlış alarm | Süre (s), p = P_fiz |
|---|---|---|---|---|---|---|
| Seri referans | 12/27 | 31/36 | 52/61 | 95/124 | 1/70 | — |
| Paralel (Z4 Task) | 12/27 | 31/36 | 52/61 | 95/124 | 1/70 | Ölçülmedi |
| Paralel + `--onbin 10` (İ3) | 12/27 | 31/36 | 52/61 | 95/124 | 1/70 | Ölçülmedi |

**İ3 – D kümesinde geri bulma.** Binlemesiz Task çıktısı 240 yıldızın tamamında seri referansla uyumluydu. Enjekte edilen 124 gezegenin aynı 95’i her iki paralel koşulda da bulundu (%76,61). Binleme sonrasında geri bulma oranı 0,00 yüzde puan değişti. Her iki koşulda da 70 sinyalsiz yıldız arasındaki tek yanlış alarm aynı yıldıza aitti (%1,43).

**Yerel süre karşılaştırması (p = 4).** GCC 11.4 ve VMware ortamında, `OMP_PLACES=cores` ve `OMP_PROC_BIND=close` ile bir ısınmadan sonraki beş ölçümün medyanı alındı. Binleme ile kullanılan nokta sayısı 3.243.214’ten 978.817’ye, hesap süresi 78,605268 s’den 29,350717 s’ye düştü. Aynı ekipte 49,254551 s (%62,66) tasarruf sağlandı. Bu kazanç işlenen veri miktarındaki azalmayı yansıtır. Tablo 7’nin son sütunu için `p = P_fiz` ölçümü henüz alınmadı.

[İ3 deney betiği](test/i3_onbin.py) yerel `D-0i1tsui6` koşusunda `make -C kod test_i3_d I3_P=4` komutuyla çalıştırıldı. `tablo7.csv` ve `fark.csv` dosyaları koşunun sonuçlarını içerir.

## 6. Gerçek veri sonucu

**Z4-B ile gerçek veri alt kümesi.** Grubun 14 Aralık karşılaştırmasında Sektör 61 diliminden her 20. yıldız seçildi (36 yıldız, 561.371 nokta). Seri sürüm 40,753 s, sekiz iş parçacıklı Task sürümü 6,354 s sürdü (6,41 kat hızlanma). Her iki Task koşusunda da (1 ve 8 iş parçacığı) 36 yıldızın tamamı seri referansla uyuştu. Tablo 8 bütün dilimin sonucuna ayrılmıştır.

**Tablo 8. Dilim sonucu**

| Alan | Sentetik prova | Gerçek sektör |
|---|---|---|
| Grup / sektör | | |
| Dilimdeki TIC sayısı / indirilen / atlanan | | — |
| Toplam nokta sayısı | | |
| Süre (s), p = P_fiz | | |
| Güçlü aday sayısı | | |
| Bilinen TOI geri bulma (bulunan / dilimdeki) | | |
| `yanlis_pozitif_adayi` / `incelenecek` | | |

**Tablo 9. İnceleme formları özeti**

| TIC | Periyot (g) | Derinlik (ppm) | SDE | Bayraklar | Grubun kararı | Diğer grubun kararı |
|---|---|---|---|---|---|---|
| | | | | | | |
| | | | | | | |

[Dilimde öne çıkan adaylar ve inceleme formlarındaki kararların gerekçesi.]

## 7. Tartışma

[Karşılaşılan sorunlar, beklenmeyen sonuçlar ve daha fazla zaman olsaydı denenecekler.]

## 8. Görev dağılımı

**Tablo 10. Görev dağılımı**

| Öğrenci (ad, no: ilk 2 ve son 3 hane, ör. 23\*\*\*490) | Üstlendiği adımlar (Z/İ) | Ortak işe katkısı (indirme, prova, inceleme) |
|---|---|---|
| Yasin Engin (23\*\*\*510) | Z3 deterministik indirgeme, Z4-B görev tabanlı arama, İ3 önceden binleme | GCC/Clang doğrulaması, taşınabilir test ve Makefile hedefleri, periyot blok boyutu deneyleri, Nested ile karşılaştırma, D kümesinde süre ve geri bulma analizi |
| | | |
| | | |

## 9. Hazır kod ve yapay zekâ beyanı

**Z2, İ1 ve İ4.** Ödevdeki `kod/bls_seri.c` temel alındı. Z2 periyot döngüsü, SIMD taraması, paralel detrend ve bu deneylerin raporlanmasında OpenAI Codex desteği kullanıldı.

**Z3.** Başlangıç kodu olarak ödevle verilen `kod/bls_seri.c` kullanıldı; seri referans değiştirilmedi. `test/z3_indirgeme.c` testinin, Makefile'daki Z3 hedeflerinin ve bu raporun Z3 açıklamalarının hazırlanmasında OpenAI Codex desteği kullanıldı.

**Z4-B ve İ3.** Görev tabanlı sürüm ve önceden binleme seçeneği ödevin BLS uygulaması üzerine geliştirildi. Testlerin hazırlanması, ölçüm kayıtlarının karşılaştırılması ve bu bölümlerin yazımında OpenAI Codex desteği kullanıldı.

[Diğer grup üyelerinin hazır kod ve yapay zekâ kullanım beyanları buraya eklenecektir.]
