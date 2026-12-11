# Ötegezegen Avı: Grup NN Raporu

> Bu dosya bir şablondur. Köşeli parantez içindeki açıklamalar silinip yerine grubun metni yazılmaktadır. Tablolar dışındaki metin toplamda en çok 1500 kelimeyle sınırlıdır. Şekiller `sekil/` klasörüne konmakta ve rapora `![Şekil 1](sekil/...)` biçiminde eklenmektedir.

| Alan | Değer |
|---|---|
| Grup | NN |
| Sözcü öğrenci no | 23\*\*\*490 biçiminde |
| Depo | https://github.com/kullanici/openmp-exoplanet-hunt-grupNN |
| Gerçek veri | Sektör 61, `grupNN.lcb` |

## 1. Özet

[3–5 cümle: seçilen son strateji, G2'de p = P_fiz için elde edilen hızlanma, D kümesindeki geri bulma oranı ve dilimde bulunan güçlü aday sayısı.]

## 2. Paralelleştirme stratejisi

**Z3 – Toplam ve deterministik argmax indirgemesi.** `kod/bls_paralel.c` içinde düzeltilmiş spektrumun toplamı ve kareler toplamı `reduction(+:top,top2)` ile paralelleştirildi. Argmax için puanı ve periyot indeksini birlikte tutan `EnIyi` yapısı ve `declare reduction(en_iyi:...)` tanımlandı. Birleştirme işleminde büyük puan, puanlar eşitse küçük indeks seçildi; böylece seri sürümün eşitlik kuralı korundu. Thread-özel argmax başlangıç değeri `{-INFINITY, INT_MAX}` olarak belirlendi. İndirgeme döngüsünde `schedule(static)` kullanıldı. Bu aşamada yıldız ve periyot tarama döngüleri seri bırakıldı; yalnızca Z3 uygulandı. Kayan noktalı toplamların işlem sırası değişebileceği için SDE uyumu referans toleranslarıyla denetlendi.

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

**Z3 ölçüm durumu.** Z3 için yapılan yerel çalıştırmalar doğruluk kontrolü amaçlıdır. Tek koşuluk süreler, ödevin 1 ısınma ve 5 tekrarın medyanına dayanan resmî performans ölçümleri olarak değerlendirilmedi. Z3 için henüz resmî hızlanma veya verimlilik sonucu raporlanmamıştır.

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

**Z3 – Yerel doğrulama.** Yalnızca Z3'ün uygulandığı sürüm, Linux/VMware ortamında GCC 11.4.0 ve Clang 14 ile, `-O3 -march=native -fopenmp -Wall -Wextra` bayrakları kullanılarak derlendi. `OMP_PLACES=cores` ve `OMP_PROC_BIND=close` ile aşağıdaki kontroller her iki derleyicide gerçekleştirildi:

| Veri kümesi | Thread sayıları | Her derleyicide seri referansla uyum |
|---|---|---|
| kucuk | 1, 2, 4, 8, 12 | Her koşuda 6/6 yıldız |
| G1-ffi | 8 | 64/64 yıldız |
| G2-karisik | 8 | 8/8 yıldız |
| G3-uzun | 8 | 1/1 yıldız |

Toplam 16 uçtan uca koşunun tamamı programın `--ref` kontrolünü geçti. Bu kontrol, periyodun göreli farkının veya SR'nin göreli farkının `10⁻⁶` değerinden küçük, SDE'nin mutlak farkının ise `10⁻³` değerinden küçük olmasını gerektirir. Ayrıca kullanıcı tanımlı indirgeme; eşit maksimumlar, negatif değerler, tek elemanlı diziler ve eleman sayısından fazla thread bulunması durumlarında sınandı. Dört veri düzeni, dört dizi uzunluğu ve beş thread sayısı, dört tekrar ile her derleyicide 320 paralel koşuda kontrol edildi; tüm argmax ve toplam kontrolleri geçti. Bu testler, D kümesindeki geri bulma değerlendirmesinin yerine geçmez.

Z3 doğrulama kanıtları: [özel indirgeme test kodu](test/z3_indirgeme.c), [GCC/Clang özel indirgeme test kaydı](sonuc/z3/indirgeme_testleri.log) ve [16 uçtan uca koşunun kaydı](sonuc/z3/dogrulama.log). Özel indirgeme test kaydı derleme/çalıştırma komutlarını, derleyici sürümlerini ve kaynakların SHA-256 değerlerini içerir. Kayıtlardaki süreler yerel doğrulama koşularına aittir.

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
| Yasin Engin (23\*\*\*510) | Z3: toplam ve deterministik argmax indirgemesi | Z3 kaynak kodu ve GCC/Clang ile yerel doğrulama |
| | | |
| | | |

## 9. Hazır kod ve yapay zekâ beyanı

**Z3.** Başlangıç kodu olarak ödevle verilen `kod/bls_seri.c` kullanıldı ve seri referans değiştirilmedi, indirgeme testi ve  Makefile'daki paralel derleme hedefi OpenAI Codex desteği kullanıldı.

[Diğer grup üyelerinin hazır kod ve yapay zekâ kullanım beyanları buraya eklenecektir.]
