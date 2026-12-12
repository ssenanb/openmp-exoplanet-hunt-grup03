# Z2 üzerinde İ1 ve İ4 deneyleri

Bu yerel deneyleri Lenovo IdeaPad 1 15ALC7 üzerinde AMD Ryzen 7 5700U ile yaptım. İşlemcide 8 fiziksel çekirdek ve 16 mantıksal işlemci var. Resmî sunucu sonuçları için aynı deneylerin iş kuyruğunda çalıştırılması gerekiyor.

## İ1 ile ne yaptım ve ne öğrendim?

Bir periyottaki noktaların faz kutularını SIMD ile hesapladım. İki nokta aynı kutuya düşebildiği için kutulara ekleme işlemini ayrı ve sıralı tuttum. Pencere puanlarını hesaplarken geçersiz adaylarda payı sıfır, paydayı bir yaptım. Böylece geçersiz bölme yapmadan maksimum puanı buldum. En iyi periyodun ayrıntılarını seri karşılaştırma sırasıyla çıkardım.

Derleyici raporunu okuyarak hangi döngülerin vektörleştiğini kontrol etmeyi öğrendim. GCC’de ilk derlemede hedef döngüler vektörleşmedi. İ1’e kayan nokta işlemlerinde tuzak oluşmayacağını varsayan `-fno-trapping-math` bayrağını ekledim. Dolayısıyla süreler kod ve derleme bayrağı değişikliğinin birlikte etkisini gösteriyor.

GCC 13.3 [vektörleştirme çıktısından](vektor.txt) iki satır, sırasıyla faz indeksi ve kutu puanı hesabını gösteriyor.

```text
kod/bls_paralel_z2.c:245:34: optimized: loop vectorized using 32 byte vectors
kod/bls_paralel_z2.c:271:32: optimized: loop vectorized using 32 byte vectors
```

Clang 18.1’in `-Rpass=loop-vectorize` ve `-Rpass-missed=loop-vectorize` çıktılarında faz indeksleri dört elemanlı vektörlerle işlendi. Clang maksimum puan döngüsünü vektörleştiremedi. Aynı OpenMP yönergesinin farklı derleyicilerde nasıl sonuç verdiğini bu çıktılardan kontrol ettim.

### 8 thread ile süreler

| Derleyici | Girdi | Z2 (s) | Z2 + İ1 (s) | Süre değişimi |
|---|---|---:|---:|---:|
| gcc-13.3 | G1 | 2.666 | 1.139 | -57.3% |
| gcc-13.3 | G2 | 4.124 | 3.110 | -24.6% |
| gcc-13.3 | G3 | 2.217 | 1.604 | -27.7% |
| clang-18.1 | G1 | 2.659 | 2.421 | -8.9% |
| clang-18.1 | G2 | 4.211 | 3.423 | -18.7% |
| clang-18.1 | G3 | 2.256 | 1.544 | -31.5% |

## İ4 ile ne yaptım ve ne öğrendim?

G3’te her thread’e ardışık bir nokta grubu verdim. Her thread kendi medyan tamponunu ve pencere sınırlarını kullandı. Geçerli noktaları özgün sırayla sıkıştırmak için paralel hesaplamanın bitmesini bekledim. Bu sayede ortak bir sayacı eşzamanlı güncellemenin yol açacağı veri yarışını önledim.

GCC ile seri G3 süresi 7.692556 s. Hızlanmayı S = T_seri / T_p, Karp–Flatt değerini e = (1/S − 1/p) / (1 − 1/p) ile hesapladım. p = 1 için payda sıfırdır.

| Thread | Z2 (s) | Z2 + İ4 (s) | Süre değişimi | Z2 e | Z2 + İ4 e |
|---:|---:|---:|---:|---:|---:|
| 1 | 7.345 | 10.060 | +37.0% | — | — |
| 2 | 5.226 | 5.174 | -1.0% | 0.3586 | 0.3451 |
| 4 | 2.916 | 3.029 | +3.9% | 0.1721 | 0.1917 |
| 8 | 2.217 | 1.940 | -12.5% | 0.1866 | 0.1454 |
| 16 | 1.914 | 1.672 | -12.7% | 0.1988 | 0.1651 |

GCC’de 1 ve 4 thread ile süre uzarken 8 ve 16 thread ile yaklaşık %13 kısaldı. Tek bir medyan karşılaştırmasından bu farkların nedenini kesin olarak belirleyemem.

Clang 18.1 ile 8 thread’de Z2 2.256 s, Z2 + İ4 1.745 s sürdü. Karp–Flatt değerinin iş dağıtımı ve senkronizasyon maliyetlerinden de etkilendiğini öğrendim. Bu değer tek başına detrend süresini vermez.

## Ölçümleri nasıl aldım?

Her iki deneyi ayrı ayrı Z2 ile karşılaştırdım. Paralel koşularda `OMP_PLACES=cores`, `OMP_PROC_BIND=close` ve periyot döngüsünde `OMP_SCHEDULE=dynamic,1` kullandım. Her satır bir ısınmanın ardından beş hesaplama süresinin medyanıdır. Yüzdeler aynı derleyici ve thread sayısındaki Z2 medyanına göredir. Eksi değer daha kısa süreyi gösterir.

Üç seri referans ve 22 paralel ölçüm [CSV dosyasında](olcumler.csv) yer alıyor. Paralel koşuların tamamı GCC seri referansıyla `--ref` kontrolünü geçti. G1’de 64, G2’de 8, G3’te 1 yıldız karşılaştırıldı.

Depo kökünden [ölçüm betiğini](../../test/z2_i1_i4.sh) çalıştırmak için

```bash
make -C kod veri_z4_hizli
bash test/z2_i1_i4.sh
```
