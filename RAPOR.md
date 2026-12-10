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

**Z2 – İç paralellik.** Yıldızlar sırayla işlendi. Her yıldız için `yildiz_ara()` fonksiyonundaki periyot denemeleri `omp parallel` ve `omp for` ile thread’lere dağıtıldı. Her thread, `S` ve `C` tamponlarını paralel bölge içinde bir kez ayırıp kendi denemelerinde yeniden kullandı. Her denemenin puanı `sr[k]` dizisindeki ilgili konuma yazıldı. `schedule(runtime)` üzerinden chunk boyu yeniden derleme yapılmadan değiştirildi.

[Z1, Z3, Z4 ve uygulanan ileri adımlar burada açıklanacaktır.]

## 3. Ölçüm ortamı

**Tablo 1. Ölçüm ortamı**

| Alan | Değer |
|---|---|
| Sunucu / işlemci modeli | Z2 yerel deneyleri: Lenovo dizüstü |
| Fiziksel çekirdek / mantıksal işlemci / NUMA düğümü | |
| Çekirdek türleri (ör. P/E) ve frekans | |
| Derleyiciler ve sürümleri | Z2 yerel: GCC 13.3 |
| Derleme bayrakları | Z2 yerel: `-O3 -march=native -fopenmp -Wall -Wextra` |
| `OMP_PLACES` / `OMP_PROC_BIND` | Z2 yerel paralel ölçümler: `cores` / `close` |
| Tekrar sayısı / raporlanan istatistik | Tablo 2: tek çalıştırma. Chunk deneyi: 1 ısınma ve 5 ölçümün medyanı. |

## 4. Süre ve hızlanma

Tablo 2’deki Z2 süreleri, dizüstünde `dynamic,8` ile yapılan tek çalıştırmalardan alındı. Tablolar 3 ve 5’teki Z2 değerleri de bu yerel sürelerden hesaplandı. Seri ve paralel çalıştırmalarda işlemciye bağlama ayarları aynı değildi. Bu nedenle bu değerler ön sonuç olarak kaydedildi.

**Tablo 2.1. Süre (s), girdi: G1-ffi, derleyici: GCC 13.3 (yerel)**

| p | Seri | Dış, `static` | Dış, `dynamic,1` | İç (periyot) | Son strateji (Z4) |
|---|---|---|---|---|---|
| 1 | 9.672 | | | | |
| 2 | | | | | |
| 4 | | | | | |
| 8 | | | | 1.976 | |
| 16 | | | | | |
| P_fiz = | | | | | |
| P_mant = | | | | | |

**Tablo 2.2. Süre (s), girdi: G2-karisik, derleyici: GCC 13.3 (yerel)**

| p | Seri | Dış, `static` | Dış, `dynamic,1` | İç (periyot) | Son strateji (Z4) |
|---|---|---|---|---|---|
| 1 | 17.599 | | | | |
| 2 | | | | | |
| 4 | | | | | |
| 8 | | | | 3.784 | |
| 16 | | | | | |
| P_fiz = | | | | | |
| P_mant = | | | | | |

**Tablo 2.3. Süre (s), girdi: G3-uzun, derleyici: GCC 13.3 (yerel)**

| p | Seri | Dış, `static` | Dış, `dynamic,1` | İç (periyot) | Son strateji (Z4) |
|---|---|---|---|---|---|
| 1 | 9.942 | | | 6.435 | |
| 2 | | | | 4.833 | |
| 4 | | | | 2.837 | |
| 8 | | | | 1.835 | |
| 16 | | | | 1.482 | |
| P_fiz = | | | | | |
| P_mant = | | | | | |

**Tablo 3. Hızlanma S = T_seri / T_p ve verim E = S / p, p = P_fiz**

Z2 sütunlarında `p = 8` için yerel ön sonuçlar verilmiştir.

| Girdi | Dış dyn.: S | Dış dyn.: E | İç: S | İç: E | Son strateji: S | Son strateji: E |
|---|---|---|---|---|---|---|
| G1-ffi | | | 4.895 | 0.612 | | |
| G2-karisik | | | 4.651 | 0.581 | | |
| G3-uzun | | | 5.418 | 0.677 | | |

**Tablo 4. Verim hızı, p = P_fiz, son strateji.** "Katlama hızı" = Σ (n_kullanilan × n_periyot) / süre; çıktı CSV'sinden hesaplanmaktadır.

| Girdi | yıldız/s | katlama hızı (10⁹ nokta·periyot/s) |
|---|---|---|
| G1-ffi | | |
| G2-karisik | | |
| G3-uzun | | |

**Tablo 5. Karp–Flatt deneysel seri payı e = (1/S − 1/p) / (1 − 1/p)**

| p | G2, son strateji: e | G3, iç: e | G3, iç + paralel detrend (İ4): e |
|---|---|---|---|
| 2 | | -0.0278 | |
| 4 | | 0.0471 | |
| 8 | | 0.0681 | |
| P_fiz | | | |

G3’te iki thread ile hesaplanan negatif Karp–Flatt değeri, yerel sürelerden elde edilen hızlanmanın 2’yi biraz aşmasından kaynaklandı. Ölçüm koşulları aynı olmadığı için bu değer gerçek seri işlem payı olarak yorumlanmadı.

**Tablo 6. Schedule ve strateji karşılaştırması, p = P_fiz, süre (s)**

| Strateji | G1-ffi | G2-karisik | G3-uzun |
|---|---|---|---|
| Dış, `static` | | | |
| Dış, `dynamic,1` | | | |
| Dış, `guided` | | | |
| Dış, LPT + `dynamic,1` (İ2) | | | |
| İç, chunk = 32 (yerel ön seçim) | | | 1.837 (yerel medyan, p = 8) |
| İç içe / task + taskloop (Z4) | | | |
| + `simd` (İ1) | | | |

G3’te 8 thread ile chunk boyları 1, 8, 32 ve 128 için medyan süreler sırasıyla 1.945, 1.944, 1.837 ve 2.042 saniye oldu. Dört ayar da seri referansla uyumlu sonuç verdi. En düşük medyan süreyi veren `dynamic,32`, yerel ön seçim olarak belirlendi.

## 5. Doğruluk ve geri bulma

**Z2 – Seri referansla karşılaştırma.** `dynamic,8` ile küçük veri kümesinde ve G3’te 1, 2, 4, 8 ve 16 thread denendi. Her çalıştırmada küçük veri kümesinde 6/6, G3’te 1/1 yıldız seri referansla uyumlu çıktı. G1 ve G2’de 8 thread ve `dynamic,8` ile sırasıyla 64/64 ve 8/8 yıldız uyumluydu. G3’teki dört chunk ayarı da seri referans kontrolünü geçti.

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
| | | |
| | | |
| | | |

## 9. Hazır kod ve yapay zekâ beyanı

[Hazır koddan ya da yapay zekâ araçlarından alınan her parça burada belirtilmektedir: hangi dosya, hangi kısım, hangi araç. Kullanılmadıysa "Kullanılmamıştır." yazılmaktadır.]