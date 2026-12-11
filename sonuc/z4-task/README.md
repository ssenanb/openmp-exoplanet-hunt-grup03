# Z4-B yerel doğrulama ve blok karşılaştırması

## Doğruluk kayıtları

- `indirgeme_testleri.log`: task reduction için 960 kontrol; kayıt içindeki kaynak özeti o koşunun sürümünü tanımlar.
- `g3_dogrulama.log`: tek uzun yıldız, 1/4/8 thread ile seri referans uyumu.
- `g1_g2_dogrulama.log`: G1'de 64, G2'de 8 yıldız; 1/4/8 thread ile seri referans uyumu. CSV alanları yazılan hassasiyette eşit.

## Blok boyutu: G2, 4 thread

Ölçüm `ortak/bench.h` değiştirilmeden, her seçenek için bir ısınma ve beş tekrarın medyanı ile yapıldı. Süre, `hepsini_isle()` çağrısını kapsar; dosya okuma/yazmayı kapsamaz. Detrend ve spektrum düzeltmesi dahil tüm yıldız işlemleri süreye dahildir. Ortam VMware, GCC 11.4; `-O3 -march=native -fopenmp -Wall -Wextra`, `OMP_DYNAMIC=FALSE`, `OMP_PLACES=cores`, `OMP_PROC_BIND=close`.

| Periyot blok boyutu | Medyan süre (s) | Seri referans uyumu |
|---|---:|---|
| 32 | 6.872989 | 8/8 |
| 64 | 7.195035 | 8/8 |
| 256 | 6.957967 | 8/8 |

G1 ve G3 için aynı deneyin özeti aşağıdadır:

| Girdi | 32 | 64 | 256 | En düşük |
|---|---:|---:|---:|---:|
| G1-ffi, 4 thread | 3.020332 s | 2.867119 s | 2.927255 s | 64 |
| G2-karisik, 4 thread | 6.872989 s | 7.195035 s | 6.957967 s | 32 |
| G3-uzun, 4 thread | 6.607518 s | 6.493546 s | 2.340191 s | 256 |

G3 tek uzun yıldız olduğu için görev oluşturma ve tampon ayırma maliyeti küçük bloklarda belirginleşiyor. Üç girdinin birlikte kullanılacağı tek varsayılan için **256** seçildi: G3'teki kazanç büyük, G1 ve G2'deki farklar küçüktür. Bu seçim bir sanal makinede, tek thread sayısı ve tek ölçüm oturumuyla yapılmıştır; diğer makinelerde yeniden ölçüm yapılmalıdır. Ortak ölçüm düzeneği yalnız medyanı kaydeder; bu kayıtta beş tekrarın ayrı süreleri ve dağılımı yoktur. Bunlar blok seçimi ölçümleridir; Z4'ün Z1/Z2/nested yaklaşımlarına üstünlüğünü kanıtlamaz.

Ham medyan satırları `blok_g2_p4.csv`, `blok_g1_p4.csv`, `blok_g3_p4.csv` ve tamamlayıcı G3 koşusu `blok_g3_p4_dev.csv` içindedir. Kaynak/girdi özetleri ilgili `.json`, derleme ve çalıştırma komutları ilgili `.log` dosyalarındadır. İndirgeme görev büyüklüğü 256'da sabit tutuldu; değiştirilen yalnız BLS periyot blok boyutudur.

Deneyi proje kökünden tekrar çalıştırmak için (`GIRDI` ve `REFERANS` yollarını mevcut dosyalarla değiştirin):

```bash
python3 test/z4_blok_olc.py --girdi GIRDI --ref REFERANS --thread 4 --sonuc sonuc/z4-task/blok_g2_p4_yeni.csv
```

## Geniş doğruluk matrisi

`test/z4_dogruluk_matrisi.py` ile varsayılan 256 blok boyutunda toplam 27 uçtan uca koşu yapıldı. `kucuk`, G1, G2, G3 ve gerçek TIC 757030 için 1/2/4/8/12 thread; D-doğrulama için 1 ve 4 thread kullanıldı. Her koşu seri CSV ile karşılaştırıldı:

| Girdi | Koşu sayısı | Sonuç |
|---|---:|---|
| kucuk | 5 | 6/6 yıldız, tüm thread sayılarında uyumlu |
| G1-ffi | 5 | 64/64 yıldız, tüm thread sayılarında uyumlu |
| G2-karisik | 5 | 8/8 yıldız, tüm thread sayılarında uyumlu |
| G3-uzun | 5 | 1/1 yıldız, tüm thread sayılarında uyumlu |
| TIC757030 | 5 | 1/1 yıldız, tüm thread sayılarında uyumlu |
| D-dogrulama | 2 | 240/240 yıldız, 1 ve 4 thread’de uyumlu |

Toplam sonuç [CSV](dogruluk_matrisi.csv), komut ve program çıktıları [log](dogruluk_matrisi.log) dosyasındadır. D kümesinde seri referans 220,760 s, Z4 task sürümü p=1’de 219,587 s ve p=4’te 71,527 s ölçülmüştür; bunlar aynı makinedeki tek koşu süreleridir ve resmî hızlanma tablosu yerine geçmez.

## Başka bilgisayarda çalıştırma

Depo kökünde GCC ve OpenMP kuruluyken hızlı taşınabilir doğrulama:

```bash
make -C kod test_z4_matrix
```

Bu hedef sentetik `kucuk`, G1, G2 ve G3 paketlerini yerelde üretir; veri ve çıktı dosyaları `.gitignore` kapsamındadır. Thread sayıları bilgisayarın işlemci sayısına göre 1, 2, 4 ve en fazla 8 olarak seçilir. D kümesi uzun sürdüğü için ayrıca çalıştırılır:

```bash
make -C kod test_z4_matrix_d
```

Gerçek bir `.lcb` paketini de eklemek için:

```bash
python3 test/z4_dogruluk_matrisi.py --real /path/to/star.lcb --threads 1 2 4 8
```

Varsayılan raporlar `.cache/z4-task/dogruluk_matrisi.csv` ve aynı adlı `.log` dosyasına yazılır; böylece test çalıştırmak kaynak dosyalarını değiştirmez.
