# Z4 testleri ve ölçümleri

Bu klasördeki testler `kod/bls_seri.c`, `ortak/bench.h` ve Z4 uygulamasını değiştirmez. Üretilen `.lcb`, çalıştırılabilir dosya, CSV ve log dosyaları `.gitignore` kapsamındadır.

## Gereksinimler

- GCC ve OpenMP desteği (`gcc`, `libgomp`)
- Python 3
- Linux, WSL2 veya macOS üzerinde `make`

Derleme bayrakları ödev kurallarındaki varsayılanlardır: `-O3 -march=native -fopenmp -Wall -Wextra`.

## Hızlı doğrulama

Depo kökünden çalıştırın:

```bash
make -C kod test_z4_task
```

Bu test eşit maksimum, negatif değer, tek eleman, boş task parçaları, toplam ve deterministik argmax durumlarını sınar. Başarılı çıktı 960 kontrolün geçtiğini bildirir.

## Taşınabilir uçtan uca test

```bash
make -C kod test_z4_matrix
```

Komut sentetik `kucuk`, G1, G2 ve G3 paketlerini depo içinde üretir; seri referansları oluşturur ve Z4’ü bilgisayarın çekirdek sayısına göre 1, 2, 4 ve en fazla 8 thread ile çalıştırır. Her koşulda periyot, SR ve SDE seri referansla karşılaştırılır.

D kümesi uzun sürdüğü için ayrıca çalıştırılır:

```bash
make -C kod test_z4_matrix_d
```

Gerçek bir yerel `.lcb` paketi eklemek için:

```bash
python3 test/z4_dogruluk.py --real /dosya/yolu/star.lcb --threads 1 2 4 8
```

Raporlar varsayılan olarak `.cache/z4-task/dogruluk_matrisi.csv` ve `.log` dosyalarına yazılır.

## Task blok boyutu deneyi

Önce hızlı veri ve seri referans üretin:

```bash
make -C kod veri_z4_hizli bls_seri bls_paralel_z4_task
kod/bls_seri -i kod/G2-karisik.lcb -o .cache/z4-task/G2_seri.csv
```

Ardından 32, 64 ve 256 periyot bloklarını 1 ısınma + 5 tekrar ile karşılaştırın:

```bash
python3 test/z4_blok.py \
  --girdi kod/G2-karisik.lcb \
  --ref .cache/z4-task/G2_seri.csv \
  --thread 4 --blok 32 64 256 \
  --sonuc .cache/z4-task/blok_g2_p4.csv
```

Bu deney doğruluk ve görev maliyetini karşılaştırır; resmî hızlanma tablosunun yerine geçmez.

## Resmî performans ölçümü

Önce grup deposundaki Z1 ve Z2 dallarını alın:

```bash
git fetch origin sena z2-ic-paralellik
make -C kod veri_z4_hizli
python3 test/resmi_olcum.py --threads 1 2 4 8 12
```

Script seri, Z1, Z2 ve Z4 sürümlerini G1, G2 ve G3’te ortak `bench.h` ile ölçer. Her koşulda 1 ısınma, 5 tekrar ve medyan kullanılır; `dogru=1` olmayan sonuçlar geçersizdir. Resmî sunucu ölçümleri ödevdeki iş kuyruğu kuralına göre alınmalıdır.

Sonuçlar `sonuc/z4-task/resmi_olcumler.csv`, ayrıntılı kayıt `resmi_olcumler.log` dosyasına yazılır. Hızlanma ve verimlilik:

```text
S = T_seri / T_paralel
E = S / p
```

## Ek güvenlik kontrolleri

Küçük veri üzerinde bellek hatası aramak için ayrı bir geliştirme derlemesi kullanılabilir:

```bash
gcc -O1 -g -fsanitize=address,undefined -fopenmp \
  -Iortak kod/bls_paralel_z4_task.c -o .cache/z4-task/z4_sanitize -lm
kod/bls_seri -i kod/kucuk.lcb -o .cache/z4-task/kucuk_seri.csv
.cache/z4-task/z4_sanitize \
  -i kod/kucuk.lcb -o .cache/z4-task/kucuk_sanitize.csv \
  --ref .cache/z4-task/kucuk_seri.csv
```

Sanitizer koşusu performans ölçümü değildir. `OMP_DYNAMIC=FALSE`, `OMP_PLACES=cores` ve `OMP_PROC_BIND=close` doğruluk/ölçüm koşularında sabit tutulmalıdır.

## Test dosyalarının amacı

| Dosya | Amaç |
|---|---|
| `z3_indirgeme.c` | Z3 indirgeme birim testi |
| `z4_task_indirgeme.c` | Task reduction ve özel argmax testi |
| `z4_dogruluk.py` | Taşınabilir uçtan uca seri karşılaştırması |
| `z4_blok.py` | Task blok boyutu deneyi |
| `resmi_olcum.py` | G1/G2/G3 için seri–Z1–Z2–Z4 ölçümü |
