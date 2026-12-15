# Z4-A için iç paralellik eşiği

`IC_ESIK` bir yıldızın denenecek periyot sayısı (`nf`) için alt sınırdır.
`nf >= IC_ESIK` olduğunda periyot döngüsü bir iç ekip ister. Bu sayı yıldız
sayısını, veri noktası sayısını veya Z4-B'deki blok boyutunu ifade etmez.
İndirgeme için ayrıca koşulsuz bir `parallel for` vardır. Eşik yükseltilse
bile indirgeme ikinci bir ekip isteyebilir.

## Çalıştırma

Depo kökünde Python 3.8 veya üzeri, NumPy, Git ve OpenMP destekli GCC gerekir.
G girdilerinin üretimi için `make` de gereklidir. Komutlar Linux ve WSL için
yazılmıştır. Başka bir derleyici için örneğin `--cc gcc-14` verilebilir.
Yalnızca güvendiğiniz bir kaynağı derleyin. İncelenen sürümü sabitlemek için
ilk iki komutu kullanın.

```bash
git fetch origin sena
python3 test/z4_ic_esik.py --dal acb05f605309c01ae33a735890c64446f9811a6b
```

`--dal` verilmezse yereldeki `origin/sena` okunur. Yerel bir C dosyası için
`--kaynak kod/bls_paralel_z4-1.c` kullanılabilir. Dal değiştirilmez. Her koşu
ayrı bir `.cache/z4-ic-esik/` alt dizini açar ve yolunu ekrana yazar.
`ortam.csv` kaynak sürümünü, özet değerlerini ve derleyiciyi içerir.

## 1. Süre ölçmeyen tanı testleri

### Z3 indirgemesini tek başına sınama

```bash
python3 test/z4_ic_esik.py --z3
```

Bu seçenek Sena’nın `yildiz_ara` içindeki gerçek indirgeme döngüsünü kullanır.
Tanı derlemesinde spektrum düzeltmesinden sonra her yıldıza farklı bir sınama
dizisi verilir. [Bağımsız seri kontrol](z3_ic_indirgeme.h) ilk en büyük
elemanı sıkı büyüktür karşılaştırmasıyla seçer. İndirgeme değeri, indeksi ve
sonraki hesapta kullanılacak `k_en` ayrı ayrı sınanır. Toplam ve kareler
toplamı için `long double` başvuru hesabı kullanılır. Tolerans, terimlerin
mutlak toplamı veya kareler toplamı ile `4 × (nf + 1) × DBL_EPSILON`
çarpımıdır. Bu seçim zıt işaretli terimler birbirini götürürken sıfıra
yakın bir toplama bölmeyi önler.

| Değişken | Sınama amacı |
|---|---|
| 7 dizi | Sıfırlar, negatifler, en sonda maksimum, farklı parçalarda eşit maksimum, 1,0 ile sonraki temsil edilebilir sayı, zıt işaretlerle iptal ve farklı büyüklükte terimler |
| 8 uzunluk | 1, 2 ve 3 ile boş iş parçaları, 7 ile eşit bölünmeyen iş, 255–257 ile eşik çevresi, 1.025 ile daha uzun ve tek sayılı dizi |
| 5 ekip ayarı | 1×1 temel kontrol, 1×4 yalnız iç, 2×2 ve 2×3 eşzamanlı yıldızlar, toplam üst sınır 2 olan 2×2 ile tek kişiye düşen iç ekip |
| 3 tekrar | Aynı koşulda olası tutarsızlıkları aramak için kısa tekrar dizisi |

Beklenen kapsam 120 program çalıştırmasında 840 yıldız kontrolüdür.
`z3_tani.csv` gerçek ekip boyutlarını ve sınanan diziyi kaydeder.
Yapay spektrumdan üretilen aday dosyaları bilimsel değerlendirmede kullanılmaz.
Hatalı değer, sıra veya ekip durumunda program sıfırdan farklı kodla çıkar.

### Z3 ve Z4-A birlikte

Seçeneksiz çalıştırma önce Z3 testlerini, ardından yapay dizi eklemeden
aşağıdaki kontrolleri çalıştırır. Bu aşamada da indirgeme, her yıldızın
kendi düzeltilmiş spektrumu üzerinden bağımsız seri hesapla karşılaştırılır.

Tanı programı `--olc` kullanmaz. Sayaçlar yalnızca derleyiciye
gönderilen bellek içi kopyaya eklenir. Kaynak ve `bench.h` dosyaları değişmez.
İzleme noktalarından biri bulunamazsa deney hata verir.

| Soru | Deney ve beklenen davranış |
|---|---|
| Eşitlikte iç ekip açılıyor mu? | 10 günlük eğride `--pmax` ayarlanarak 255, 256 ve 257 periyot üretilir. Seri çıktı bu sayıları doğrular. 2×2 ekipte 256 eşiği sırasıyla 1, 2, 2 kişilik periyot ekipleri oluşturmalıdır. 128 ve 512 her zaman açık ve kapalı kontrolleridir. |
| Her periyot tam bir kez işlendi mi? | Her `k` için atomik sayaç tam 1 olmalıdır. Sonuçta en iyi periyot doğru kalsa bile atlanmış veya yinelenmiş iterasyonlar yakalanır. |
| Spektrum değişti mi? | Düzeltme öncesindeki bütün `double sr[k]` değerleri seri sürümle bayt bayt karşılaştırılır. CSV'de SDE dışındaki sütunlar ve TIC sırası aynı olmalıdır. SDE mutlak farkı 0,001'den küçük olmalı ve 7 sınırındaki karar değişmemelidir. |
| Periyot sayısı iş yükünü tek başına açıklıyor mu? | 481 ve 4.801 noktalı iki eğri aynı 10 günü kapsar. Aynı `nf` değerinde katlama işi farklıdır. 8 ve 12 günlük eğriler aynı pakette eşik altı ve üstünü oluşturur. |
| Ekip paylaşımı sonucu etkiliyor mu? | 1×1 denetimdir. 1×4, 2×2 ve 4×1 aynı üst sınırı iç ve dış ekipler arasında farklı dağıtır. 2×2 ayrıca toplam sınır 2 ile çalışır. Bu durumda iç ekibin tek kişi kalması beklenir. |
| İş dağıtımı ve girdi sırası sonucu etkiliyor mu? | İç döngüde `static`, `dynamic,1`, `dynamic,8` ve `guided,8` ile düz ve ters sıra denenir. 1 en küçük parçayı, 8 toplu dağıtımı sınar. Dış döngü `guided` kalır. 2×2 ve `dynamic,1` düz sırada toplam beş kez denenir. |

`tani.csv` her koşu ve yıldız için bir satır içerir. `kosul` eşiğin sonucunu,
`ic_gercek` gözlenen periyot ekibini, `indirgeme` indirgeme ekibini gösterir.
`periyotlar` iş parçacığı başına iterasyon sayılarını, `yerler` OpenMP yer
numaralarını verir. Bu sayılardan eşit süre veya aynı anda çalışan toplam
iş parçacığı sayısı çıkarılamaz. Testin geçmesi tüm olası veri yarışlarını dışlamaz.

## 2. Veriye göre eşik seçimi

```bash
python3 test/z4_ic_esik.py --profil
```

Seri program G1, G2 ve G3 için yeni referans üretir. `yildizlar.csv` her yıldızın
işlenen nokta sayısını ve `nf` değerini gösterir. `araliklar.csv` aynı yıldız
kümesini seçen tüm tam sayı eşiklerini iki ucu dahil `alt` ve `ust` ile gruplar.
Bir yıldız ancak eşik `nf + 1` değerine ulaştığında dışarıda kalır.
`katlama_payi` seçilen yıldızların toplam `n_kullanilan × nf` içindeki payıdır.
Bu bir işlem sayısı tahminidir. Kutu tarama, bellek, indirgeme ve ekip kurma
maliyetlerini içermez.

## 3. İsteğe bağlı yerel süre deneyi

```bash
python3 test/z4_ic_esik.py --tara --ekip 2 4
python3 test/z4_ic_esik.py --tara --girdi G2-karisik --ekip 4 2 --plan dynamic,8 --esik 256 20000 40000 65536
```

İlk komut 2 dış ve en fazla 4 iç iş parçacığı kullanır. `OMP_THREAD_LIMIT=8`
toplamı sınırlar. `OMP_DYNAMIC=FALSE`, `OMP_PLACES=cores` ve `OMP_PROC_BIND=spread`
ile dış ekiplerin yerlerini ayırmayı amaçlar. Makinenize uygun bir ekip seçin.
Ekip düzeninin etkisini incelemek için yalnızca `--ekip` değerini değiştirin.
Planın etkisi için yalnızca `--plan` değişsin. Yukarıdaki ikinci komut farklı
bir deney örneğidir.

0 koşulu her zaman açar. 64–1.024 aralığı 256'nın çevresini sınar. 16.384
ilk periyot grubunun altındadır. 20.000 ve 40.000 değerleri bir, iki ve üç
sektörlük eğrilerin bu girdilerdeki periyot kümelerini ayırır. 65.536 bütün
bu girdiler için periyot ekibini kapatır. Yeni veride sınırları profilden seçin.

`kararlar.csv` her eşik için beklenen seçimi gösterir. Eşdeğer eşiklerin yalnızca
bir temsilcisi derlenip ölçülür. Varsa 256 tercih edilir. `sureler.csv` gerçek
ölçümleri, `bench.csv` ise ham `bench.h` kaydını içerir. Ham kayıtta `p` dış
ekip boyutudur. Toplam üst sınır için `sureler.csv` içindeki `sinir` sütununu
kullanın. Her ölçüm izleme olmadan 1 ısınma ve 5 tekrarın medyanıdır.
Her çıktı seri referansla kontrol edilir. Süreleri karşılaştırırken aynı
makine, ekip ve planı kullanın. Resmî ölçümler için ödevdeki sunucu kuyruğu
ve bağlama kurallarını izleyin.

<a id="ek-deneyler"></a>
## 4. Z4-A için beş ek deney

[Deney betiği](z4_ic_deney.py) varsayılan olarak sekiz yapay yıldızla çalışır.
İlk dört satırdaki BLS deneylerinde Sena'nın Z4-A kodunu derleyiciye gönderirken
yalnızca sınanan koşulu değiştirir. Ekip maliyeti için ayrı bir
[POSIX ve OpenMP programı](z4_ekip_maliyeti.c) kullanır.
Kaynak dosyalar ve rapor değişmez. Depo kökünde aşağıdaki komutları çalıştırın.

```bash
git fetch origin sena
python3 test/z4_ic_deney.py
```

Yalnızca ilgilendiğiniz deneyleri seçebilirsiniz. Her satır ayrı bir örnektir.

```bash
python3 test/z4_ic_deney.py --deney z3
python3 test/z4_ic_deney.py --deney oran abonelik --butce 8
python3 test/z4_ic_deney.py --deney maliyet --surec 11
python3 test/z4_ic_deney.py --deney uyarlama --girdi G2-karisik --is-esik 100000000 500000000
python3 test/z4_ic_deney.py --girdi G1-ffi G2-karisik G3-uzun
```

G paketleri için `make` gerekir. Tam boyutlu deneyler uzun sürebilir.
`--dal`, `--kaynak` ve `--cc` seçenekleri yukarıdaki gibi çalışır.
Yalnız `maliyet` seçildiğinde Sena'nın dalına ihtiyaç duyulmaz.

### Karşılaştırma düzeni

`P` mantıksal işlemci bütçesidir. Varsayılan 4'tür. İki dış iş parçacığına
eşit büyüklükte, en az ikişer kişilik iç ekip ayırabilmek için 4 veya daha
büyük bir çift sayı seçin. Bu sayı sürecin erişebildiği işlemci sayısını
aşamaz. `OMP_PLACES=threads(P)` ve `OMP_PROC_BIND=spread` kullanılır.
Fiziksel çekirdek paylaşımı ve sanal makine yükü süreleri etkileyebilir.
Dış döngü yıldızları `guided`, iç döngü periyotları `static` planıyla dağıtır.
Ortak başlangıç ayarı 2 dış × P/2 iç, `IC_ESIK=256` ve koşulsuz Z3 indirgemesidir.

| Deney | Ne değişiyor ve neden? |
|---|---|
| `oran` | Çarpımı P olan tüm dış × iç ekipler denenir. P=4 için 1×4 bir yıldıza, 4×1 farklı yıldızlara öncelik verir. 2×2 her iki düzeyi kullanır. |
| `z3` | Periyot döngüsü sabit kalır. Yalnızca indirgemeye `if(nf >= eşik)` eklenir. Mini pakette 128, 256 ve 511 periyot vardır. 256 eşitlik durumunu, 384 yalnız uzun eğrileri, 65.536 tek kişilik indirgemeyi sınar. G paketlerinde 20.000, 40.000 ve 65.536 kısa, orta ve uzun eğrileri ayırmak için kullanılır. |
| `abonelik` | Aynı P işlemci üzerinde 2×P istenir. `OMP_THREAD_LIMIT` önce P, sonra 2P olur. Yalnızca sınırın etkisini görmek için bu iki satırı karşılaştırın. Ortak başlangıç ayarı da kontrol olarak ölçülür. |
| `uyarlama` | Sabit periyot koşulunun yerine `(int64_t)m * nf >= iş_eşiği` denenir. `m` kullanılan nokta sayısıdır. Aynı 256 periyotta 481 ve 4.801 noktalı eğriler farklı miktarda katlama işi üretir. 250.000 ve 1.000.000 mini pakette orta ve ağır işleri ayırır. G paketlerinde 100 ve 500 milyon, özellikle karışık G2 girdisinde farklı alt kümeler seçmek içindir. |
| `maliyet` | Aynı ekip düzeninde ilk ve sonraki bölge sürelerini karşılaştırır. Doğrudan POSIX iş parçacığı oluşturma maliyetini de ayrıca ölçer. |

İş yükü yaklaşık bir katlama sayısıdır. 64 bit çarpım büyük girdilerde
32 bit taşmasını önler. Eşikler araştırma için başlangıç değerleridir.
Aynı yıldızları seçen iki eşik arasındaki süre farkı tek başına bir seçim
avantajı göstermez.

### Çıktılar nasıl okunur?

Her çalıştırma başında yazılan dizine bakın. Ortak ayarlar bir kez ölçülür.
İzleme ile süre ölçümü ayrı programlarda yapılır. İzleme her periyodun bir
kez işlendiğini, spektrumun seriyle eşleştiğini ve Z3 sonucunu denetler.

- `deneyler.csv` içindeki `medyan_s` bir ısınmadan sonraki beş sürenin
  saniye cinsinden medyanıdır. `sure_farki_yuzde` aynı girdide ortak
  başlangıç ayarına göre süre değişimidir. Negatif değer daha kısa süre
  demektir. `ham_satir` başlık dahil `bench.csv` satır numarasını verir.
  Ham kayıttaki `p` yalnızca dış ekip boyutudur.
- `ekipler.csv` her izleme ve yıldız için gözlenen sayıları verir.
  `ic_paralel` ve `z3_paralel` özetleri birden fazla katılımcı kullanan
  yıldız sayılarının medyanıdır. `is_esik=0` özgün periyot koşulunu,
  `z3_esik=0` koşulsuz indirgemeyi gösterir.
- Aşırı abonelik koşulları beş kez, diğerleri bir kez izlenir.
  `tepe` periyot bölgesinde aynı anda bulunan en fazla katılımcı sayısıdır.
  `asim_sayisi / iz_tekrar` bu sayının P'yi aştığı izlemelerin oranıdır.
  Bariyerde bekleyenler de sayılır. Bu sayaç işletim sisteminin anlık
  işlemci kullanımını ölçmez. Sıfır aşım diğer bölgeleri veya koşuları
  kapsamaz.
- `maliyet_ham.csv` her bağımsız süreçte ilk çağrıyı ve sonraki 31 çağrıyı
  kaydeder. `maliyet.csv` varsayılan yedi süreçteki 7 ilk ve 217 sonraki
  örneğin medyanlarını mikrosaniye cinsinden verir. `dis`, `ic` ve
  `ic_tek` dış, iç ve tek kişilik iç bölgeyi gösterir. OpenMP süreleri
  bölgeye girişi, katılımcı sayımını ve eşzamanlamayı kapsar. Çalışma
  zamanı mevcut iş parçacıklarını yeniden kullanabilir. `pthread_create`
  tek bir oluşturma çağrısının dönüşüne kadar geçen süredir.
  `pthread_create_join` aynı iş parçacığının bitmesini beklemeyi de içerir.
