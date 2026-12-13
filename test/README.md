# Z4 ve İ3 testleri

Bu klasördeki testler `kod/bls_seri.c`, `ortak/bench.h` ve Z4 uygulamasını değiştirmez. Üretilen `.lcb`, çalıştırılabilir dosya, CSV ve log dosyaları `.gitignore` kapsamındadır.

## Gereksinimler

- GCC ve OpenMP desteği (`gcc`, `libgomp`)
- Python 3
- Linux, WSL2 veya macOS üzerinde `make`

Derleme bayrakları ödev kurallarındaki varsayılanlardır: `-O3 -march=native -fopenmp -Wall -Wextra`.

## İ3 önceden binleme

Depo kökünden `make -C kod test_i3` ile dört yıldızlık hızlı kontrolü çalıştırın.
Bu kontrolde üst periyot 0,8 gündür. Tablo 7 için 240 yıldızlı D paketini
varsayılan periyot aralığıyla çalıştırın. Aşağıdaki örnekteki 4 yerine
ölçüm makinesinin fiziksel çekirdek sayısını verin.

```bash
make -C kod test_i3_d I3_P=4
```

Binlemesiz Task seri referansla denetlenir. Aynı ekipte `--onbin 10` ile
süre ve geri bulma tekrar ölçülür. Her iki süre de bir ısınma sonrası beş
tekrarın medyanıdır. `.cache/i3/` altındaki `tablo7.csv` S/N gruplarını,
geri bulmayı ve yanlış alarmları, `fark.csv` süre kazancını ve yüzde puan
farkını verir. Binlemeli koşunun ham `dogru` alanı seri uyum kanıtı
sayılmaz. İ3 kazancı aynı paralel uygulamada binlemenin etkisidir.

## Z4-A iç içe paralellik ve eşik deneyleri

### Test özeti

Depo kökünden aşağıdaki komutlardan birini çalıştırın. Makefile bu daldaki
`kod/bls_paralel_z4-1.c` dosyasını kullanır. Dal değiştirmek veya GitHub'dan
ayrıca kaynak indirmek gerekmez. Python 3, NumPy ve OpenMP destekli bir
derleyici gerekir. İstatistikler için SciPy de kurulu olmalıdır.

| Komut | Kapsam |
|---|---|
| `make -C kod test_z4_ic` | Z3 indirgemesi, eşit maksimumlar, eşik sınırları, periyot sayımı ve seri spektrum uyumu |
| `make -C kod test_z4_esik` | G1, G2 ve G3 üzerinde sabit `IC_ESIK` seçeneklerinin ayrı taraması |
| `make -C kod test_z4_deney` | Mini pakette ekip oranı, Z3 eşiği, ekip oluşturma maliyeti, aşırı abonelik ve uyarlanabilir eşik |
| `make -C kod test_z4_kaynak` | Mini pakette Nested yük dengesi, bariyer beklemesi, Nested ve Task bellek karşılaştırması |
| `make -C kod test_z4_tam` | Doğrulama, ardından G1–G3 üzerinde beş deney, istatistik ve kaynak ölçümleri. Sabit eşik taraması ayrı çalışır. |

Tek paket için `make -C kod test_z4_tam Z4_GIRDI=G2-karisik` kullanın.
Derleyiciyi `CC=gcc` veya `CC=clang` ile seçebilirsiniz. Sonuçlar
`.cache/z4-ic-esik/` altına yazılır. Bu dizin Git tarafından yok sayılır.

### Başka bir daldaki sürümü sınama

[Ayrıntılı deney kılavuzu](z4_ic_esik.md) sınır değerlerini, görev dağılımını,
spektrum kontrolünü ve ölçüm sonuçlarının nasıl yorumlanacağını açıklar.
Depo kökünde NumPy kurulu bir Python 3 ortamıyla çalıştırın.

```bash
git fetch origin sena
python3 test/z4_ic_esik.py --z3
python3 test/z4_ic_esik.py
```

`--z3` yalnızca Sena’nın Z4-A kaynağındaki iç içe indirgemeyi sınar.
Seçeneksiz komut aynı kontrolleri ve Z4-A sınır testlerini birlikte çalıştırır.
İki komuttan birini seçmeniz yeterlidir. İkisi de süre ölçümü başlatmaz.

### Z4-A için beş ek deney

En az dört mantıksal işlemciyle depo kökünde çalıştırın.

```bash
python3 test/z4_ic_deney.py
```

Bu komut ekip oranlarını, Z3 indirgeme eşiğini, iş parçacığı oluşturma
maliyetini, aşırı aboneliği ve iş yüküne göre eşik seçimini inceler.
[Deney kılavuzunun 4. bölümü](z4_ic_esik.md#ek-deneyler) tek deney seçimini,
G girdilerini ve yerel CSV dosyalarını açıklar.

### Tam veriyle süre, yük dengesi ve bellek

Depo kökünde, OpenMP destekli GCC, Git, make, NumPy ve SciPy ile çalıştırın.
Önce hızlı kontrol için iki komuttan da `--girdi` ve devamını çıkarabilirsiniz.
Ölçümleri sırayla çalıştırın. Her komut kendi çıktı dizinini ekrana yazar.

```bash
python3 test/z4_ic_deney.py --istatistik --girdi G2-karisik G1-ffi G3-uzun
python3 test/z4_kaynak.py --girdi G2-karisik G1-ffi G3-uzun
```

- `sure_ham.csv` her ayarda bir ısınma ve beş hesap süresi içerir.
  `istatistik.csv` ısınmayı dışlar. Medyan, ortalama, örnek standart sapması
  ve ortalamanın Student t yöntemiyle yaklaşık %95 güven aralığı saniye
  cinsindendir. CV, standart sapmanın ortalamaya oranının yüzdesidir.
  Aynı süreçteki beş tekrar bağımsız olmayabilir. Bu aralık küçük farkların
  anlamlı olduğunu tek başına göstermez. İç zamanlayıcı yalnız hesap çağrısını,
  `bench.h` medyanı ek zamanlayıcı maliyetini de kapsar.
- `dis_yuk.csv` Nested dış üyesinin yıldız sayısını, sorumlu olduğu periyotları,
  yıldız işleme süresini (iç ekip dahil), kendi işlemci süresini ve son bariyerde
  geçen süreyi verir. `periyot_yuk.csv` yıldız ve ekip üyesine göre fiilen
  işlenen periyotları gösterir. İç üyeler her yıldız için ayrı yorumlanır.
  İç ve dış süreler örtüştüğünden toplanmaz. Task için yalnızca periyot
  blokları izlenir. Ölçülmeyen bekleme ve CPU sütunları boş bırakılır.
- `dis_denge.csv` ve `ic_denge.csv` aynı ekipte en uzun ve en kısa çalışma
  süresinin farkını ve en uzun sürenin ortalamaya oranını gösterir.
  Tanı derlemesi döngünün örtük bariyerini açık bariyerle değiştirir.
  Bekleme süresine bariyer maliyeti dahildir.
- `bellek_ham.csv` her ayar için üç ayrı süreçteki tepe RSS ölçümünü
  KiB cinsinden verir. Linux'ta hesap sonundaki `VmHWM` okunur.
  `bellek.csv` medyan ve maksimum tepeyi, ayrı tanı koşusundan da periyot
  tamponlarının toplam ayrılan baytını ve iki malloc çağrısının maliyetini
  verir. Toplam bayt aynı anda kullanılan RAM'i göstermez.
  `--bellek-tekrar` süreç sayısını ayarlar.

Varsayılan bütçe dört mantıksal işlemcidir. Bellek testi 1, 2 ve 4 sınırlarını
ve son sınırdaki 1×4, 2×2, 4×1 dağılımlarını dener. Task tek ekip kullanır.
Her aday çıktısı seriyle karşılaştırılır. `--dal` ile Nested sürümünü,
`--task` ile bellek testindeki Task dosyasını seçebilirsiniz. Bunlar yerel
tanı deneyleridir. Resmî sunucu ölçümlerini ayrıca alın.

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

Ölçüm betiği çalışma ağacındaki Z1, Z2 ve teslim kaynaklarını kullanır.

```bash
python3 test/resmi_olcum.py --threads 1 2 4 8 12
```

Script seri, Z1, Z2 ve Z4 sürümlerini G1, G2 ve G3’te ortak `bench.h` ile ölçer. Her koşulda 1 ısınma, 5 tekrar ve medyan kullanılır; `dogru=1` olmayan sonuçlar geçersizdir. Resmî sunucu ölçümleri ödevdeki iş kuyruğu kuralına göre alınmalıdır.

Kontroller geçince sonuçlar `sonuc/olcumler.csv` ve `sonuc/olcumler.log` dosyalarına yazılır. `--output` ile başka bir çıktı yolu verilebilir.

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
