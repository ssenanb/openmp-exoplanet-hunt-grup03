# Ötegezegen Avı: Grup NN Raporu

> Bu dosya bir şablondur. Köşeli parantez içindeki açıklamalar silinip yerine grubun metni yazılmalıdır. Tablolar dışındaki metin toplamda en çok 1500 kelime olmalıdır. Şekiller `sekil/` klasörüne konmalı ve rapora `![Şekil 1](sekil/...)` biçiminde eklenmelidir.

| Alan | Değer |
|---|---|
| Grup | NN |
| Sözcü öğrenci no | 23\*\*\*490 biçiminde |
| Depo | https://github.com/kullanici/openmp-exoplanet-hunt-grupNN |
| Gerçek veri | Sektör 61, `grupNN.lcb` |

## 1. Özet

[3–5 cümle: seçilen son strateji, G2'de p = P_fiz için elde edilen hızlanma, D kümesindeki geri bulma oranı ve dilimde bulunan güçlü aday sayısı.]

## 2. Paralelleştirme stratejisi

**Z3 – Toplam ve deterministik argmax indirgemesi.** `kod/bls_paralel_z3.c` içinde düzeltilmiş spektrumun toplamı ve kareler toplamı `reduction(+:top,top2)` ile paralelleştirildi. Argmax için puanı ve periyot indeksini birlikte tutan `EnIyi` yapısı ve `declare reduction(en_iyi:...)` tanımlandı. Birleştirme işleminde büyük puan, puanlar eşitse küçük indeks seçildi; böylece seri sürümün eşitlik kuralı korundu. Thread-özel argmax başlangıç değeri `{-INFINITY, INT_MAX}` olarak belirlendi. İndirgeme döngüsünde `schedule(static)` kullanıldı. Bu aşamada yıldız ve periyot tarama döngüleri seri bırakıldı; yalnızca Z3 uygulandı. Kayan noktalı toplamların işlem sırası değişebileceği için SDE uyumu referans toleranslarıyla denetlendi.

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

**Z3 ölçüm durumu.** Yerel çalıştırmalar doğruluk kontrolü amaçlıdır. Z3 için henüz resmî hızlanma veya verimlilik sonucu raporlanmamıştır; performans tabloları ölçümler tamamlandığında doldurulacaktır.

**Tablo 2. Süre (s), girdi: ______ , derleyici: ______** (G1, G2, G3 için ayrı tablo)

| p | Seri | Dış, `static` | Dış, `dynamic,1` | İç (periyot) | Son strateji (Z4) |
|---|---|---|---|---|---|
| 1 | | | | | |
| 2 | | | | | |
| 4 | | | | | |
| 8 | | | | | |
| 16 | | | | | |
| P_fiz = | | | | | |
| P_mant = | | | | | |

**Tablo 3. Hızlanma S = T_seri / T_p ve verim E = S / p, p = P_fiz**

| Girdi | Dış dyn.: S | Dış dyn.: E | İç: S | İç: E | Son strateji: S | Son strateji: E |
|---|---|---|---|---|---|---|
| G1-ffi | | | | | | |
| G2-karisik | | | | | | |
| G3-uzun | | | | | | |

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
| Dış, `static` | | | |
| Dış, `dynamic,1` | | | |
| Dış, `guided` | | | |
| Dış, LPT + `dynamic,1` (İ2) | | | |
| İç, chunk = ____ | | | |
| İç içe / task + taskloop (Z4) | | | |
| + `simd` (İ1) | | | |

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
| | | |
| | | |

## 9. Hazır kod ve yapay zekâ beyanı

**Z3.** Başlangıç kodu olarak ödevle verilen `kod/bls_seri.c` kullanıldı; seri referans değiştirilmedi. `kod/bls_paralel_z3.c` içindeki Z3 indirgemelerinin, `test/z3_indirgeme.c` testinin, Makefile'daki Z3 hedeflerinin ve bu raporun Z3 açıklamalarının hazırlanmasında OpenAI Codex desteği kullanıldı.

[Diğer grup üyelerinin hazır kod ve yapay zekâ kullanım beyanları buraya eklenecektir.]
