/* Yalnızca tanı derlemesinde yildiz_ara içinden çağrılır. */
#include <float.h>

static void z3_dizi(double *x, int n, int tur)
{
    for (int k = 0; k < n; k++) {
        switch (tur) {
        case 0: x[k] = 0; break;
        case 1: x[k] = -(double)(k % 5 + 1); break;
        case 2: x[k] = k == n - 1 ? 4 : -2; break;
        case 3: x[k] = k == n / 4 || k == n - 1 ? 3 : 0.25; break;
        case 4: x[k] = k == n - 1 ? nextafter(1.0, 2.0) : 1.0; break;
        case 5: x[k] = k % 2 ? -0.1 : 0.1; break;
        case 6: x[k] = k % 3 == 0 ? 1e-9 : (k % 3 == 1 ? 1.0 : -1.0); break;
        default: abort();
        }
    }
}

/* Bağımsız seri hesap. Üretimdeki en_iyi_sec burada kullanılmaz. */
static void z3_kontrol(long long tic, const double *x, int n, int indeks,
                       double en_deger, int secilen, double top, double top2)
{
    int ilk = 0;
    long double toplam = 0, kare = 0, mutlak = 0;
    for (int k = 0; k < n; k++) {
        if (!isfinite(x[k])) abort();
        if (x[k] > x[ilk]) ilk = k;
        long double v = x[k];
        toplam += v;
        kare += v * v;
        mutlak += fabsl(v);
    }
    /* İptal durumunda toplam sıfıra yaklaşabilir. Hata sınırı terimlerin
       mutlak toplamına, kareler içinse kareler toplamına göre ölçeklenir. */
    long double sinir = 4.0L * (n + 1) * DBL_EPSILON;
    if (indeks != ilk || secilen != ilk || en_deger != x[ilk] ||
        !isfinite(top) || !isfinite(top2) ||
        fabsl(top - toplam) > sinir * mutlak || fabsl(top2 - kare) > sinir * kare) {
        fprintf(stderr, "Z3 hatası TIC=%lld nf=%d indeks=%d seçilen=%d beklenen=%d "
                "top=%.17g beklenen=%.17Lg top2=%.17g beklenen=%.17Lg\n",
                tic, n, indeks, secilen, ilk, top, toplam, top2, kare);
        exit(6);
    }
}
