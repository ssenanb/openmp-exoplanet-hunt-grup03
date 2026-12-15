# Ötegezegen Avı: Grup 03 Raporu

> Bu dosya bir şablondur. Köşeli parantez içindeki açıklamalar silinip yerine grubun metni yazılmalıdır. Tablolar dışındaki metin toplamda en çok 1500 kelime olmalıdır. Şekiller `sekil/` klasörüne konmalı ve rapora `![Şekil 1](sekil/...)` biçiminde eklenmelidir.

| Alan | Değer |
|---|---|
| Grup | 03 |
| Sözcü öğrenci no | 23\*\*\*491 biçiminde |
| Depo | https://github.com/ssenanb/openmp-exoplanet-hunt-grup03 |
| Gerçek veri | Sektör 61, `grup03.lcb` |

## 1. Özet

[3–5 cümle: seçilen son strateji, G2'de p = P_fiz için elde edilen hızlanma, D kümesindeki geri bulma oranı ve dilimde bulunan güçlü aday sayısı.]


## 2. Paralelleştirme stratejisi

**Z1 – Dış yıldız döngüsünün paralelleştirilmesi:** `kod/bls_paralel_z1.c` içindeki `hepsini_isle`fonksiyonunun içindeki yıldız döngüsü `#pragma omp parallel for` ile paralelleştirildi. static, dynamic,1 ve guided schedule türleri G1, G2 ve G3 veri setleri üzerinde karşılaştırıldı. 

**Z3 – Toplam ve deterministik argmax indirgemesi.** `kod/bls_paralel_z3.c` içinde düzeltilmiş spektrumun toplamı ve kareler toplamı `reduction(+:top,top2)` ile paralelleştirildi. Argmax için puanı ve periyot indeksini birlikte tutan `EnIyi` yapısı ve `declare reduction(en_iyi:...)` tanımlandı. Birleştirme işleminde büyük puan, puanlar eşitse küçük indeks seçildi; böylece seri sürümün eşitlik kuralı korundu. Thread-özel argmax başlangıç değeri `{-INFINITY, INT_MAX}` olarak belirlendi. İndirgeme döngüsünde `schedule(static)` kullanıldı. Bu aşamada yıldız ve periyot tarama döngüleri seri bırakıldı; yalnızca Z3 uygulandı. Kayan noktalı toplamların işlem sırası değişebileceği için SDE uyumu referans toleranslarıyla denetlendi.

**Z4 – İç içe paralellik ile birleşik strateji:**  G1'de dış yıldız paralelliğinin, G3'te ise iç periyot paralelliğinin öne çıkması ve G2'deki heterojen iş dağılımı dikkate alınarak Z1 (dış döngü), Z2 (iç periyot döngüsü) ve Z3 (indirgeme) adımları `kod/bls_paralel_z4-1.c` içinde birleştirildi. İç içe paralellik için omp_set_max_active_levels(2) kullanılarak en fazla iki aktif seviye sınırlandırıldı ve parallel for yapısı seçildi. Böylece hem çok yıldızlı (G1) hem uzun eğrili (G3) hem de dengesiz (G2) girdilerde aşırı abonelik kontrol altında tutularak tek bir ortak strateji kurgulandı.

**İ2 – Tahmini maliyete göre LPT sıralaması ve dinamik dağıtım:** `kod/bls_paralel_i2.c` içindeki `hepsini_isle` fonksiyonunda her yıldız için `n x T` tahmini maliyeti hesaplandı ve orijinal veri dizileri korunarak indeks dizisi üzerinden qsort ile azalan sırada (LPT) sıralandı. Yıldız döngüsü `#pragma omp parallel for schedule(dynamic, 1)` ile paralelleştirilerek en maliyetli yıldızların erken başlatılması sağlandı ve elde edilen süreler `dynamic,1` dağıtımıyla karşılaştırıldı.


[Z1, Z2, Z4 ve uygulanan ileri adımlar burada açıklanacaktır. Z4 kararı ölçümle gerekçelendirilecektir.]

## 3. Ölçüm ortamı

**Tablo 1. Ölçüm ortamı**

| Alan | Değer |
|---|---|
| Sunucu / işlemci modeli | |
| Fiziksel çekirdek / mantıksal işlemci / NUMA düğümü | |
| Çekirdek türleri (ör. P/E) ve frekans | |
| Derleyiciler ve sürümleri | |
| Derleme bayrakları | |
| `OMP_PLACES` / `OMP_PROC_BIND` | |
| Tekrar sayısı / raporlanan istatistik | |

## 4. Süre ve hızlanma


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

**Tablo 2.1** incelendiğinde, yıldız sayısı yeterli ve iş yükleri dengeli olduğu için dış döngü çekirdekleri verimli besler. Bu nedenle p arttıkça süre düzenli düşmektedir. Ancak p=20 `static`'te sürenin 2.557 s'ye çıkması, yüksek iş parçacığı sayısında eşit statik bloklamanın zamanlama ve çekişme yükünü artırmasından kaynaklandığı düşünülmektedir.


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

**Tablo 2.2** incelendiğinde, ağır ve hafif yıldızların birlikte bulunması iş yükünü dengesizleştirmektedir. Bu yüzden `dynamic,1` çoğu seviyede daha hızlıdır. `static` dağıtımda ağır işlerin aynı bloğa yığılması ve artan thread ek yükü süreyi 12.277 s'ye çıkararak seri sürenin altına düşürür.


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

**Tablo 2.3** incelendiğinde, az sayıda çok uzun zaman tabanlı yıldız bulunması dış paralelliğin çekirdekleri dolduramamasına yol açmaktadır. Bu nedenle süre tüm p değerlerinde 9.031–12.061 s bandında kalarak neredeyse hiç iyileşmemektedir. p=14 `dynamic,1`'de sürenin 12.061 s'ye çıkması, paralellik kazancı üretmeyen iş yüküne dinamik zamanlama ek yükünün binmesinden kaynaklandığı ve uzun eğrilerde iç paralelliğin (Z2/Z4) gereğini gösterdiğini düşünüdürmektedir.


**Tablo 3. Hızlanma S = T_seri / T_p ve verim E = S / p, p = P_fiz**

| Girdi | Dış dyn.: S | Dış dyn.: E | İç: S | İç: E | Son strateji: S | Son strateji: E |
|---|---|---|---|---|---|---|
| G1-ffi | 7.79 | 0.56 | | | | |
| G2-karisik | 1.64 | 0.12 | | | | |
| G3-uzun | 0.85 | 0.06| | | | |

**Tablo 3** incelendiğinde, fiziksel çekirdek sayısında dış dinamik zamanlama `G1-ffi`'de güçlü hızlanma ($S = 7.79$, $E = 0.56$) üretirken, `G2-karisik`'te iş yükü dengesizliği kazancı sınırlamakta ($S = 1.64$, $E = 0.12$), `G3-uzun`'da ise paralellik kazancı sağlamayarak ($S = 0.85$, $E = 0.06$) iç paralelliğe geçiş ihtiyacı olduğunu göstermektedir. 


**Tablo 4. Verim hızı, p = P_fiz, son strateji.** "Katlama hızı" = Σ (n_kullanilan × n_periyot) / süre; çıktı CSV'sinden hesaplanmaktadır.

| Girdi | yıldız/s | katlama hızı (10⁹ nokta·periyot/s) |
|---|---|---|
| G1-ffi | | |
| G2-karisik | | |
| G3-uzun | | |

**Tablo 5. Karp–Flatt deneysel seri payı e = (1/S − 1/p) / (1 − 1/p)**

| p | G2, son strateji: e | G3, iç: e | G3, iç + paralel detrend (İ4): e |
|---|---|---|---|
| 2 | | | |
| 4 | | | |
| 8 | | | |
| P_fiz | | | |

**Tablo 6. Schedule ve strateji karşılaştırması, p = P_fiz, süre (s)**

| Strateji | G1-ffi | G2-karisik | G3-uzun |
|---|---|---|---|
| Dış, `static` | 0.905 | 5.484 | 9.816 |
| Dış, `dynamic,1` | 0.788 | 5.614 | 12.061 |
| Dış, `guided` | 0.887 | 6.675 | 11.410 |
| Dış, LPT + `dynamic,1` (İ2) | 1.473 | 10.208 | 11.206 |
| İç, chunk = ____ | | | |
| İç içe / task + taskloop (Z4) | | | |
| + `simd` (İ1) | | | |

**Tablo 3** incelendiğinde, `G1-ffi` girdisinde dengeli ve çok sayıda yıldız bulunması nedeniyle `dynamic,1` en iyi sonucu verirken `G2-karisik` `static` ve `dynamic,1` yakın seyretmiştir. `guided` büyük blok başlangıçları yüzünden geride kalmıştır. `G3-uzun`'da ise az sayıdaki uzun yıldız dış paralelliği doyuramadığından `static` en hızlı seçenek olmuştur. Tüm girdilerde `LPT + dynamic,1` sıralama maliyeti ve ağır yıldızların eşzamanlı bellek çekişmesi nedeniyle `dynamic,1`'in gerisinde kalmıştır.


**İ5 – Donanım ve İş Parçacığı Yerleştirme Değerlendirmesi:** test makinesindeki $P_{\text{fiz}} = 14$ fiziksel ve $P_{\text{mant}} = 20$ mantıksal çekirdek yapısı (6 P-core/12 thread + 8 E-core hibrit mimari), zamanlama stratejilerinin davranışını doğrudan etkilemektedir. `OMP_PLACES=cores` iş parçacıklarını fiziksel çekirdeklere ayırarak çekirdek içi kaynak çekişmesini önlerken, threads seçeneği P-core üzerindeki mantıksal iş parçacıklarının aynı yürütme birimlerini paylaşmasına yol açar. `OMP_PROC_BIND=close` önbellek yerelliğini korurken, spread iş parçacıklarını çekirdek kümelerine yayarak düşük p değerlerinde dahi bazı iş parçacıklarının yavaş E-core'lara düşmesine neden olabilir. P-core ve E-core arasındaki bu hız farkı nedeniyle schedule(static) eşit iş bölümü yaptığında hızlı P-core'lar bariyerde yavaş E-core'ları bekler (p=20 static koşularında G1 için 2.557 s, G2 için 12.277 s sıçraması); schedule(dynamic, 1) ise işi boşalan çekirdeğe dinamik atayarak hızlı P-core'ların daha fazla iş üstlenmesini sağlar ve çekirdek hızı asimetrisini dengeler (0.689 s ve 6.317 s).

[Tabloların yorumu: hızlanmanın nerede doygunluğa ulaştığı, Karp–Flatt e değerinin p ile nasıl değiştiği ve bunun nedeni.]

## 5. Doğruluk ve geri bulma

**Z3 – İndirgeme doğrulaması.** [Test kodu](test/z3_indirgeme.c), üretim dosyası `kod/bls_paralel_z3.c` içindeki karşılaştırıcıyı ve kullanıcı tanımlı indirgemeyi doğrudan kullanır. `make -C kod bls_paralel_z3 test_z3` komutuyla derleme ve test gerçekleştirildi. Eşit maksimumlar, negatif değerler, tek elemanlı diziler ve eleman sayısından fazla thread bulunması sınandı. Dört veri düzeni, dört dizi uzunluğu ve 1, 2, 4, 8, 12 thread ile dörder tekrar olmak üzere toplam 320 paralel koşuda argmax, toplam ve kareler toplamı kontrolleri geçti. Test hedefinde `-UNDEBUG` ile assert kontrolleri etkin tutuldu; `OMP_PLACES=cores` ve `OMP_PROC_BIND=close` kullanıldı. Bu kontroller, uçtan uca seri referans karşılaştırmasının, D kümesi geri bulma değerlendirmesinin veya performans ölçümlerinin yerine geçmez.

**Tablo 7. Geri bulma (D-dogrulama, SDE ≥ 7)**

| Sürüm | S/N 5–10 | S/N 10–15 | S/N 15–25 | Tümü | Yanlış alarm | Süre (s), p = P_fiz |
|---|---|---|---|---|---|---|
| Seri referans | | | | | | — |
| Paralel (son strateji) | | | | | | |
| Paralel + `--onbin 10` (İ3) | | | | | | |

[Paralel sürümün seri sürümle aynı adayları verip vermediği; `--onbin` kullanıldıysa geri bulmadaki değişim.]

## 6. Gerçek veri sonucu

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
| Yasin Engin (23\*\*\*510) | Z3: toplam ve deterministik argmax indirgemesi | Z3 kaynak kodu, indirgeme testi ve Makefile hedefleri |
| Sena Nur Bakır (23\*\*\*491) | Z1, Z4, İ2, İ5 | Z1 kaynak kodu ve ölçümlerin alınması, Z4 için omp_set_max_active_levels(2) ile iç içe parallel for kaynak kodunun hazırlanması, İ2 için LPT sıralaması ve ölçümlerin yapılması |
| | | |

## 9. Hazır kod ve yapay zekâ beyanı

**Z1:** Başlangıç kodu olarak ödevle verilen `kod/bls_seri.c` kullanıldı; seri referans değiştirilmedi. Uygulama öncesinde laboratuvarda paylaşılan örnek kodlar incelendi. Z1 dış paralellik kodlarının, ilgili Makefile hedeflerinin ve rapor açıklamalarının hazırlanmasında Gemini desteği alındı.

**Z3.** Başlangıç kodu olarak ödevle verilen `kod/bls_seri.c` kullanıldı; seri referans değiştirilmedi. `kod/bls_paralel_z3.c` içindeki Z3 indirgemelerinin, `test/z3_indirgeme.c` testinin, Makefile'daki Z3 hedeflerinin ve bu raporun Z3 açıklamalarının hazırlanmasında OpenAI Codex desteği kullanıldı.

**Z4-(`omp_set_max_active_levels(2) ile iç içe parallel for`):** Başlangıç kodu olarak `kod/bls_seri.c` kullanıldı; geliştirme sürecinde Z1, Z2 ve Z3 uygulamalarındaki paralellik/indirgeme yapıları referans alındı ve Makefile için verilen yapı baz alınarak düzenlendi. Kodlama ve rapor metinlerinin oluşturulmasında Gemini desteği kullanıldı.

**İ2:** Başlangıç kodu olarak `kod/bls_seri.c` kullanıldı; seri referans değiştirilmedi. LPT maliyet sıralaması ve schedule(dynamic,1) karşılaştırmasına yönelik kodların, verilen Makefile yapısı baz alınarak güncellenen hedeflerin ve rapor açıklamalarının hazırlanmasında Gemini desteği alındı.

**İ5:** Bu bölümde yeni kod yazılmadı. Yalnızca açıklama üretildi. Bilgi ve deneyimlere ek olarak deneye hazırlık raporuna çalışırken edinilen birikim temel alındı, ifadelerin toparlanmasında Gemini desteği kullanıldı.



[Diğer grup üyelerinin hazır kod ve yapay zekâ kullanım beyanları buraya eklenecektir.]
