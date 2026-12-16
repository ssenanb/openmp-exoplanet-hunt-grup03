/* Yalnızca yerel tanı. En küçük gözlenebilir iş olarak katılımcıları sayar. */
#define _POSIX_C_SOURCE 200809L
#include <omp.h>
#include <pthread.h>
#include <time.h>
#include <stdio.h>
#include <stdlib.h>

#define TUR 31

static double zaman_us(void)
{
    struct timespec t;
    if (clock_gettime(CLOCK_MONOTONIC, &t)) abort();
    return t.tv_sec * 1e6 + t.tv_nsec / 1e3;
}

static void *bos_is(void *arg)
{
    return arg;
}

static double bolge(int etkin, int beklenen)
{
    int katilim = 0;
    double bas = zaman_us();
    #pragma omp parallel if(etkin) reduction(+:katilim)
    {
        katilim += 1;
    }
    double us = zaman_us() - bas;
    if (katilim != beklenen) {
        fprintf(stderr, "Ekip boyutu %d, beklenen %d\n", katilim, beklenen);
        exit(2);
    }
    return us;
}

int main(int argc, char **argv)
{
    if (argc != 4) return 1;
    int dis = atoi(argv[1]), ic = atoi(argv[2]), yer = atoi(argv[3]);
    omp_set_max_active_levels(2);
    if (omp_get_num_places() != yer) {
        fprintf(stderr, "OpenMP %d yerine %d yer ayırdı\n", yer, omp_get_num_places());
        return 2;
    }
    for (int i = 0; i < yer; i++)
        if (omp_get_place_num_procs(i) != 1) return 3;

    double sure[5][TUR + 1];
    for (int i = 0; i <= TUR; i++) sure[0][i] = bolge(1, dis);

    /* Dış ekip hazırken bir dış iş parçacığı iç bölge açar.
       Tek başlatıcı, diğer iç ekiplerin ölçüme karışmasını önler. */
    #pragma omp parallel
    {
        #pragma omp master
        {
            for (int i = 0; i <= TUR; i++) {
                sure[1][i] = bolge(1, ic);
                sure[2][i] = bolge(0, 1);
            }
        }
    }
    /* OpenMP ekip maliyetinden ayrı POSIX denetimi. */
    for (int i = 0; i <= TUR; i++) {
        pthread_t isci;
        double bas = zaman_us();
        if (pthread_create(&isci, NULL, bos_is, NULL)) return 4;
        sure[3][i] = zaman_us() - bas;
        if (pthread_join(isci, NULL)) return 5;
        sure[4][i] = zaman_us() - bas;
    }
    const char *ad[] = {"dis", "ic", "ic_tek", "pthread_create", "pthread_create_join"};
    for (int j = 0; j < 5; j++)
        for (int i = 0; i <= TUR; i++)
            printf("%s,%d,%.9f\n", ad[j], i, sure[j][i]);
    return 0;
}
