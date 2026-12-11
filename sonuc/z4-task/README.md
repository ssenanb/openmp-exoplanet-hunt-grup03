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

Bu deneyde en düşük medyan 32'de elde edildi. Tek girdi, tek thread sayısı ve sanal makine ölçümüyle genel üstünlük veya istatistiksel anlamlılık çıkarılamaz. Ortak ölçüm düzeneği yalnız medyanı kaydeder; bu kayıtta beş tekrarın ayrı süreleri ve dağılımı yoktur. G1/G3 ve diğer thread sayıları değerlendirilmeden varsayılan 64 değiştirilmedi. Bunlar blok seçimi ölçümleridir; Z4'ün Z1/Z2/nested yaklaşımlarına üstünlüğünü kanıtlamaz.

Ham medyan satırları `blok_g2_p4.csv`, kaynak/girdi özetleri ve deney sırası `blok_g2_p4.json`, derleme ve çalıştırma komutları `blok_g2_p4.log` içindedir. İndirgeme görev büyüklüğü 256'da sabit tutuldu; değiştirilen yalnız BLS periyot blok boyutudur.

Deneyi proje kökünden tekrar çalıştırmak için (`GIRDI` ve `REFERANS` yollarını mevcut dosyalarla değiştirin):

```bash
python3 test/z4_blok_olc.py --girdi GIRDI --ref REFERANS --thread 4 --sonuc sonuc/z4-task/blok_g2_p4_yeni.csv
```
