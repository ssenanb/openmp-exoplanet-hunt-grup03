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
| Fiziksel çekirdek / mantıksal işlemci / NUMA düğümü | Z2 yerel: 8 / 16 / 1 |
| Çekirdek türleri (ör. P/E) ve frekans | |
| Derleyiciler ve sürümleri | Z2 yerel: GCC 13.3 ve Clang 18.1 |
| Derleme bayrakları | Z2 yerel: `-O3 -march=native -fopenmp -Wall -Wextra` |
| `OMP_PLACES` / `OMP_PROC_BIND` | Z2 yerel paralel ölçümler: `cores` / `close` |
| Tekrar sayısı / raporlanan istatistik | Z2 yerel seri, periyot taraması ve chunk deneyi: 1 ısınma ve 5 ölçümün medyanı. |

## 4. Süre ve hızlanma

Tablo 2’deki seri ve Z2 medyanları Lenovo dizüstünde alındı. Z2 periyot taramasında `dynamic,1` kullanıldı. Seri ve paralel koşularda `OMP_PLACES=cores` ve `OMP_PROC_BIND=close` kullanıldı. Tablolar 3 ve 5’te hızlanmalar her girdide aynı derleyicinin seri medyanına göre, yuvarlanmamış sürelerle hesaplandı. Clang ile G2’nin 4, 8 ve 16 thread koşuları, çakışan yerel çalıştırmalar nedeniyle tekrarlanarak ölçüldü.

**Tablo 2.1. Süre (s), girdi: G1-ffi**

| p | Seri | Dış, `static` | Dış, `dynamic,1` | İç (periyot) | Son strateji (Z4) |
|---|---|---|---|---|---|
| 1 | GCC: 9.524<br>Clang: 7.970 | | | GCC: 9.763<br>Clang: 10.568 | |
| 2 | | | | GCC: 5.326<br>Clang: 5.387 | |
| 4 | | | | GCC: 3.992<br>Clang: 3.802 | |
| 8 | | | | GCC: 2.595<br>Clang: 2.529 | |
| 16 | | | | GCC: 2.230<br>Clang: 2.152 | |
| P_fiz = | | | | | |
| P_mant = | | | | | |

**Tablo 2.2. Süre (s), girdi: G2-karisik**

| p | Seri | Dış, `static` | Dış, `dynamic,1` | İç (periyot) | Son strateji (Z4) |
|---|---|---|---|---|---|
| 1 | GCC: 15.523<br>Clang: 14.109 | | | GCC: 18.457<br>Clang: 20.201 | |
| 2 | | | | GCC: 9.024<br>Clang: 8.023 | |
| 4 | | | | GCC: 5.873<br>Clang: 6.065 | |
| 8 | | | | GCC: 4.091<br>Clang: 4.345 | |
| 16 | | | | GCC: 3.343<br>Clang: 3.523 | |
| P_fiz = | | | | | |
| P_mant = | | | | | |

**Tablo 2.3. Süre (s), girdi: G3-uzun**

| p | Seri | Dış, `static` | Dış, `dynamic,1` | İç (periyot) | Son strateji (Z4) |
|---|---|---|---|---|---|
| 1 | GCC: 9.002<br>Clang: 6.720 | | | GCC: 9.921<br>Clang: 15.009 | |
| 2 | | | | GCC: 5.532<br>Clang: 5.860 | |
| 4 | | | | GCC: 2.934<br>Clang: 3.248 | |
| 8 | | | | GCC: 2.027<br>Clang: 2.243 | |
| 16 | | | | GCC: 1.585<br>Clang: 1.969 | |
| P_fiz = | | | | | |
| P_mant = | | | | | |

**Tablo 3. Hızlanma S = T_seri / T_p ve verim E = S / p, p = P_fiz**

Z2 sütunlarında dizüstünün fiziksel çekirdek sayısı olan `p = 8` için yerel sonuçlar verilmiştir.

| Girdi | Dış dyn.: S | Dış dyn.: E | İç: S | İç: E | Son strateji: S | Son strateji: E |
|---|---|---|---|---|---|---|
| G1-ffi | | | GCC: 3.671<br>Clang: 3.151 | GCC: 0.459<br>Clang: 0.394 | | |
| G2-karisik | | | GCC: 3.795<br>Clang: 3.248 | GCC: 0.474<br>Clang: 0.406 | | |
| G3-uzun | | | GCC: 4.440<br>Clang: 2.996 | GCC: 0.555<br>Clang: 0.375 | | |

**Tablo 4. Verim hızı, p = P_fiz, son strateji.** "Katlama hızı" = Σ (n_kullanilan × n_periyot) / süre; çıktı CSV'sinden hesaplanmaktadır.

| Girdi | yıldız/s | katlama hızı (10⁹ nokta·periyot/s) |
|---|---|---|
| G1-ffi | | |
| G2-karisik | | |
| G3-uzun | | |

**Tablo 5. Karp–Flatt deneysel seri payı e = (1/S − 1/p) / (1 − 1/p)**

| p | G2, son strateji: e | G3, iç: e | G3, iç + paralel detrend (İ4): e |
|---|---|---|---|
| 2 | | GCC: 0.2290<br>Clang: 0.7438 | |
| 4 | | GCC: 0.1012<br>Clang: 0.3110 | |
| 8 | | GCC: 0.1145<br>Clang: 0.2385 | |
| P_fiz | | GCC: 0.1145 (yerel, p = 8)<br>Clang: 0.2385 (yerel, p = 8) | |

**Tablo 6. Schedule ve strateji karşılaştırması, p = P_fiz, süre (s)**

| Strateji | G1-ffi | G2-karisik | G3-uzun |
|---|---|---|---|
| Dış, `static` | | | |
| Dış, `dynamic,1` | | | |
| Dış, `guided` | | | |
| Dış, LPT + `dynamic,1` (İ2) | | | |
| İç, chunk = 1 (GCC) / 128 (Clang) | GCC: 2.595<br>Clang: 2.225 | GCC: 4.091<br>Clang: 4.430 | GCC: 2.027<br>Clang: 2.105 |
| İç içe / task + taskloop (Z4) | | | |
| + `simd` (İ1) | | | |

G3’te 8 thread ile yapılan yerel chunk deneyinde 1, 8, 32 ve 128 için medyan süreler sırasıyla GCC’de 1.697, 1.778, 1.749 ve 1.814 saniye, Clang’da 2.379, 2.380, 2.351, 2.134 saniye oldu. Her iki derleyicide de dört ayar seri referansla uyumlu sonuç verdi. En düşük medyana göre GCC için `dynamic,1`, Clang için `dynamic,128` seçildi. Tablo 6, her derleyicide seçilen ayarla üç girdi için alınan `p = 8` medyanlarını gösterir.

## 5. Doğruluk ve geri bulma

**Z2 – Seri referansla karşılaştırma.** `dynamic,8` ile küçük veri kümesinde ve G3’te 1, 2, 4, 8 ve 16 thread denendi. Her çalıştırmada küçük veri kümesinde 6/6, G3’te 1/1 yıldız seri referansla uyumlu çıktı. G1 ve G2’de 8 thread ve `dynamic,8` ile sırasıyla 64/64 ve 8/8 yıldız uyumluydu. G3’teki dört chunk ayarı da seri referans kontrolünü geçti. Tablolara alınan `dynamic,1` ölçümlerinin tümünde `dogru=1` ve süre pozitiftir.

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