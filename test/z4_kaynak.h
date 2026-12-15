/* Yalnız test derlemesinde, Yildiz ve Aday tanımlarından sonra eklenir. */
#include <sys/resource.h>
#include <time.h>

#ifdef KAYNAK_IZLE
typedef struct {
    long long periyot, bayt;
    int cift, yildiz, dis;
    double ayirma, aktif, bekleme, cpu;
} Kaynak;

static Kaynak *dis_kayit, *is_kayit;
static Aday *ilk_aday;
static int genislik, ekip;

static double an(void)
{
    struct timespec ts;
    if (clock_gettime(CLOCK_MONOTONIC, &ts)) abort();
    return ts.tv_sec + ts.tv_nsec * 1e-9;
}

#ifdef KAYNAK_NESTED
static double islemci(void)
{
    struct timespec ts;
    if (clock_gettime(CLOCK_THREAD_CPUTIME_ID, &ts)) abort();
    return ts.tv_sec + ts.tv_nsec * 1e-9;
}
#endif

static void hazirla(Aday *aday, int m)
{
    ilk_aday = aday;
    genislik = omp_get_thread_limit();
    ekip = omp_get_max_threads();
    if (genislik < 1 || ekip > genislik || genislik > 65536 || m < 1) abort();
    dis_kayit = calloc(ekip, sizeof *dis_kayit);
    is_kayit = calloc((size_t)m * genislik, sizeof *is_kayit);
    if (!dis_kayit || !is_kayit) abort();
}

/* Tek dış ekip. Her hücreye yalnızca ilgili yıldızın ilgili ekip üyesi yazar.
   Task bloklarında görev kesme noktaları ölçülen döngünün dışındadır. */
static Kaynak *hucre(Aday *aday)
{
    return is_kayit + (aday - ilk_aday) * genislik + omp_get_thread_num();
}

static void kaydet_tampon(Kaynak *k, int eleman, double sure)
{
    k->cift++;
    k->bayt += 2LL * eleman * sizeof(double);
    k->ayirma += sure;
}

static void yaz_kaynak(Aday *aday, int m)
{
    for (int j = 0; j < ekip; j++) {
        const Kaynak *k = dis_kayit + j;
        fprintf(stderr, "DIS,%d,%d,%lld,%.12f,%.12f,%.12f\n", j, k->yildiz,
                k->periyot, k->aktif, k->bekleme, k->cpu);
    }
    for (int i = 0; i < m; i++)
        for (int j = 0; j < genislik; j++) {
            const Kaynak *k = is_kayit + (size_t)i * genislik + j;
            if (k->cift)
                fprintf(stderr, "IS,%lld,%d,%d,%lld,%d,%lld,%.12f,%.12f,%.12f,%.12f\n",
                        (long long)aday[i].tic, k->dis, j, k->periyot, k->cift,
                        k->bayt, k->ayirma, k->aktif, k->bekleme, k->cpu);
        }
    free(dis_kayit);
    free(is_kayit);
}
#else
/* Python üst sürecinin önceki bellek tepesini saymamak için Linux'ta VmHWM. */
static void yaz_tepe(void)
{
#if defined(__linux__)
    FILE *fp = fopen("/proc/self/status", "r");
    if (!fp) { perror("/proc/self/status"); exit(2); }
    char satir[256];
    long kib = 0;
    while (fgets(satir, sizeof satir, fp))
        if (sscanf(satir, "VmHWM: %ld kB", &kib) == 1) break;
    fclose(fp);
    if (kib <= 0) abort();
    fprintf(stderr, "RSS,VmHWM,%ld\n", kib);
#else
    struct rusage r;
    if (getrusage(RUSAGE_SELF, &r)) abort();
#ifdef __APPLE__
    r.ru_maxrss /= 1024;
#endif
    fprintf(stderr, "RSS,ru_maxrss,%ld\n", r.ru_maxrss);
#endif
}
#endif
