/* Z4-B task reduction doğrulaması. Üretim dosyasının karşılaştırıcısı kullanılır.
 * Proje kökünde: make -C kod test_z4_task
 * Veriler ikili tabanda tam temsil edilir; toplamlar bu nedenle tam eşitlikle sınanır.
 * Bu test performansı veya uçtan uca aday bulmayı ölçmez.
 */
#define main bls_program_main
#include "../kod/bls_paralel_z4_task.c"
#undef main
#include <assert.h>

int main(void)
{
    const int threads[] = {1, 2, 4, 8, 12};
    const int sizes[] = {1, 2, 9, 1024};
    const int grains[] = {1, 64, 256};
    double values[1024];
    int checks = 0;
    omp_set_dynamic(0);
    for (int mode = 0; mode < 4; mode++) {
        for (int ni = 0; ni < 4; ni++) {
            int n = sizes[ni];
            for (int k = 0; k < n; k++) {
                if (mode == 0) values[k] = 0.0;            /* tümü eşit */
                if (mode == 1) values[k] = -(k % 7 + 1);   /* negatif ve eşit maksimumlar */
                if (mode == 2) values[k] = k == n-1 ? 10.0 : -1.0;
                if (mode == 3) values[k] = (k % 17 == 3) ? 99.0 : 0.25;
            }
            EnIyi expected = {values[0], 0};
            double sum = 0.0, sum2 = 0.0;
            for (int k = 0; k < n; k++) {
                sum += values[k]; sum2 += values[k]*values[k];
                if (values[k] > expected.deger)
                    expected = (EnIyi){values[k], k};
            }
            for (int ti = 0; ti < 5; ti++) {
                for (int gi = 0; gi < 3; gi++) {
                    int grain = grains[gi];
                    for (int repeat = 0; repeat < 4; repeat++) {
                        /* Üretimdeki gibi: ekip -> single -> yıldız görevi -> taskloop. */
                        #pragma omp parallel num_threads(threads[ti])
                        {
                            #pragma omp single
                            {
                                #pragma omp task
                                {
                                    EnIyi best = {-INFINITY, INT_MAX};
                                    double total = 0.0, total2 = 0.0;
                                    #pragma omp taskloop grainsize(grain) shared(values) \
                                        reduction(+:total,total2) reduction(en_iyi:best)
                                    for (int k = 0; k < n; k++) {
                                        total += values[k];
                                        total2 += values[k]*values[k];
                                        best = en_iyi_sec(best, (EnIyi){values[k], k});
                                    }
                                    /* Kontroller taskloop'un örtük taskgroup'undan sonra. */
                                    assert(best.indeks == expected.indeks);
                                    assert(best.deger == expected.deger);
                                    assert(total == sum && total2 == sum2);
                                }
                            }
                        }
                        checks++;
                    }
                }
            }
        }
    }
    EnIyi identity = {-INFINITY, INT_MAX};
    EnIyi edge = {-INFINITY, 2};
    assert(en_iyi_sec(identity, edge).indeks == 2);
    assert(en_iyi_sec(edge, identity).indeks == 2);
    puts("Z4 task reduction: eşitlik, negatif değerler, tek eleman ve toplam kontrolleri geçti.");
    printf("Doğrulanan paralel koşu: %d\n", checks);
    puts("Thread sayıları: 1,2,4,8,12; grainsize: 1,64,256; her birleşim 4 tekrar.");
    return 0;
}
