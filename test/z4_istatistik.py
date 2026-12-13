"""Yerel bench.h oturumunda hesap çağrılarının süreleri ve ortalama için t aralığı."""
import math
from statistics import mean, median, stdev

try:
    from scipy.stats import t
except ImportError as hata:
    raise ImportError("--istatistik seçeneği için SciPy gerekli. python3 -m pip install scipy") from hata


def zamanla(kod):
    # Yalnız derleyiciye giden deney kopyası. Çıktı tüm ölçümler bittikten sonra yazılır.
    isaret = "sure = bench_olc(hepsini_isle, &is);"
    if kod.count(isaret) != 1 or kod.count("int main(") != 1:
        raise ValueError("Süre deneyi için beklenen ölçüm çağrısı bulunamadı")
    return kod.replace("int main(", r"""
static double ornek[BENCH_TEKRAR + 1];
static int sira;

static void ornekle(void *arg)
{
    double bas = omp_get_wtime();
    hepsini_isle(arg);
    ornek[sira++] = omp_get_wtime() - bas;
}

int main(""").replace(isaret, r"""
        sure = bench_olc(ornekle, &is);
        if (sira != BENCH_TEKRAR + 1) abort();
        for (int j = 0; j < sira; j++)
            fprintf(stderr, "SURE,%d,%.12f\n", j, ornek[j]);
""")


def ozet(degerler):
    n = len(degerler)
    if n < 2 or any(x <= 0 or not math.isfinite(x) for x in degerler):
        raise ValueError("En az iki pozitif sonlu ölçüm gerekli")
    ort, sapma = mean(degerler), stdev(degerler)
    yaricap = float(t.ppf(0.975, n - 1)) * sapma / math.sqrt(n)
    return dict(n=n, medyan_s=median(degerler), ortalama_s=ort, std_s=sapma,
                cv_yuzde=100 * sapma / ort, alt95_s=ort-yaricap, ust95_s=ort+yaricap,
                en_az_s=min(degerler), en_cok_s=max(degerler))


def kayitlar(metin, adet=5):
    satirlar = [s.split(",") for s in metin.splitlines() if s.startswith("SURE,")]
    if [int(s[1]) for s in satirlar] != list(range(adet + 1)):
        raise ValueError("Isınma veya ölçüm süresi eksik")
    return [float(s[2]) for s in satirlar]
