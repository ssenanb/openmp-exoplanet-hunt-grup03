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
| Sunucu / işlemci modeli | Yerel Lenovo IdeaPad 1 15ALC7 (82R4); AMD Ryzen 7 5700U with Radeon Graphics |
| İşletim sistemi / çekirdek / mimari | Linux Mint 22.2 (Zara); Linux `7.0.0-44-generic`; `x86_64` |
| Fiziksel çekirdek / mantıksal işlemci / NUMA düğümü | 8 / 16 / 1; tek soket, çekirdek başına 2 thread (SMT) |
| Çekirdek türleri (ör. P/E) ve frekans | Aynı tür 8 çekirdek, P/E ayrımı yok; dinamik frekans. Sistemin bildirdiği aralık yaklaşık 0.412–4.374 GHz; boost açık. |
| Bellek | İşletim sisteminin gördüğü toplam RAM: yaklaşık 5.6 GiB |
| Önbellek | Toplam L1d: 256 KiB; L1i: 256 KiB; L2: 4 MiB; L3: 8 MiB |
| Derleyiciler ve sürümleri | GCC 13.3.0 ve Clang 18.1.3; ana süre ve hızlanma tabloları GCC sonuçlarıdır. |
| OpenMP çalışma zamanı | GCC: `libgomp` (`libgomp1` 14.2.0); Clang için kurulu çalışma zamanı: `libomp` 18.1.3 |
| Derleme bayrakları | `-O3 -march=native -fopenmp -Wall -Wextra` |
| Thread sayıları | Seri referans: 1; Z2 iç paralellik: 1, 2, 4, 8, 16 (`P_fiz = 8`, `P_mant = 16`) |
| `OMP_PLACES` / `OMP_PROC_BIND` | `cores` / `close` |
| İş dağıtımı | `schedule(runtime)`; ana GCC tablolarında `OMP_SCHEDULE=dynamic,1`. G3'te 8 thread ile chunk = 1, 8, 32, 128 karşılaştırıldı. |
| Tekrar sayısı / raporlanan istatistik | Her `--olc` çağrısında 1 ısınma + 5 ölçüm; ısınma dışarıda bırakılarak 5 sürenin medyanı raporlandı. |
| Ölçülen bölge | Yalnızca hesaplama: detrend + BLS + aday özellikleri. Girdi okuma, çıktı yazma ve seri referansla doğruluk kontrolü süreye dahil değildir. |

Donanım ve yazılım envanteri rapor güncellenirken `lscpu`, `/etc/os-release`, `uname`, `free`, derleyici sürüm çıktıları ve sistem dosyalarından doğrulandı. Frekans aralığı sistemin bildirdiği sınırları gösterir; ölçüm boyunca sabit frekans kullanıldığı anlamına gelmez. Ölçüm kayıtları GCC 13.3 ve Clang 18.1 derleyici ailelerini ve `cores` / `close` bağlama ayarlarını doğrulamaktadır.

## 4. Süre ve hızlanma

**Tablo 2.1. Süre (s), girdi: G1-ffi**

| p | Seri | Dış, `static` | Dış, `dynamic,1` | İç (periyot) | Son strateji (Z4) |
|---|---|---|---|---|---|
| 1 | 9.524 | | | 9.763 | |
| 2 | | | | 5.326 | |
| 4 | | | | 3.992 | |
| 8 | | | | 2.595 | |
| 16 | | | | 2.230 | |
| P_fiz = 8 | | | | 2.595 | |
| P_mant = 16 | | | | 2.230 | |

**Tablo 2.2. Süre (s), girdi: G2-karisik**

| p | Seri | Dış, `static` | Dış, `dynamic,1` | İç (periyot) | Son strateji (Z4) |
|---|---|---|---|---|---|
| 1 | 15.523 | | | 18.457 | |
| 2 | | | | 9.024 | |
| 4 | | | | 5.873 | |
| 8 | | | | 4.091 | |
| 16 | | | | 3.343 | |
| P_fiz = 8 | | | | 4.091 | |
| P_mant = 16 | | | | 3.343 | |

**Tablo 2.3. Süre (s), girdi: G3-uzun**

| p | Seri | Dış, `static` | Dış, `dynamic,1` | İç (periyot) | Son strateji (Z4) |
|---|---|---|---|---|---|
| 1 | 9.002 | | | 9.921 | |
| 2 | | | | 5.532 | |
| 4 | | | | 2.934 | |
| 8 | | | | 2.027 | |
| 16 | | | | 1.585 | |
| P_fiz = 8 | | | | 2.027 | |
| P_mant = 16 | | | | 1.585 | |

Tablo 2.1–2.3’teki seri ve iç paralellik süreleri, Lenovo dizüstünde GCC 13.3 ile alınan yerel medyanlardır. İç paralellikte `dynamic,1` kullanıldı. Bu dizüstünde `P_fiz = 8` ve `P_mant = 16` olduğundan bu satırlarda sırasıyla 8 ve 16 thread ölçümleri gösterildi.

**Tablo 3. Hızlanma S = T_seri / T_p ve verim E = S / p, p = P_fiz**

| Girdi | Dış dyn.: S | Dış dyn.: E | İç: S | İç: E | Son strateji: S | Son strateji: E |
|---|---|---|---|---|---|---|
| G1-ffi | | | 3.671 | 0.459 | | |
| G2-karisik | | | 3.795 | 0.474 | | |
| G3-uzun | | | 4.440 | 0.555 | | |

İç paralellik için hızlanma ve verim, yerel seri medyanlar ve 8 thread ile ölçülen sürelerden hesaplandı.

**Tablo 4. Verim hızı, p = P_fiz, son strateji.** "Katlama hızı" = Σ (n_kullanilan × n_periyot) / süre; çıktı CSV'sinden hesaplanmaktadır.

| Girdi | yıldız/s | katlama hızı (10⁹ nokta·periyot/s) |
|---|---|---|
| G1-ffi | | |
| G2-karisik | | |
| G3-uzun | | |

**Tablo 5. Karp–Flatt deneysel seri payı e = (1/S − 1/p) / (1 − 1/p)**

| p | G2, son strateji: e | G3, iç: e | G3, iç + paralel detrend (İ4): e |
|---|---|---|---|
| 2 | | 0.2290 | |
| 4 | | 0.1012 | |
| 8 | | 0.1145 | |
| P_fiz | | 0.1145 | |

**Tablo 6. Schedule ve strateji karşılaştırması, p = P_fiz, süre (s)**

| Strateji | G1-ffi | G2-karisik | G3-uzun |
|---|---|---|---|
| Dış, `static` | | | |
| Dış, `dynamic,1` | | | |
| Dış, `guided` | | | |
| Dış, LPT + `dynamic,1` (İ2) | | | |
| İç, chunk = 1 | 2.595 | 4.091 | 2.027 |
| İç içe / task + taskloop (Z4) | | | |
| + `simd` (İ1) | | | |

G3’te 8 thread ile yapılan yerel GCC chunk deneyinde en düşük medyanı `dynamic,1` verdi (1.697 saniye). Tablodaki üç süre, aynı ayarla 8 thread kullanılarak yapılan ayrı yerel GCC ölçümlerinin medyanlarıdır.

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
