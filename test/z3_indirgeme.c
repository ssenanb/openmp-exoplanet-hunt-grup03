/* Z3 doğrulaması: üretim kodundaki karşılaştırıcı ve declare reduction kullanılır.
 * Çalışma dizini: proje kökü.
 * Derleme: mkdir -p .cache/z3
 *         gcc -O3 -march=native -fopenmp -Wall -Wextra -Iortak \
 *             test/z3_indirgeme.c -o .cache/z3/test_indirgeme_gcc -lm
 * Çalıştırma: OMP_PROC_BIND=close OMP_PLACES=cores .cache/z3/test_indirgeme_gcc
 * Clang kontrolü için aynı komutta gcc yerine clang kullanılır.
 * assert kontrollerinin çalışması için -DNDEBUG kullanılmamalıdır.
 */
#define main bls_program_main
#include "../kod/bls_paralel_z3.c"
#undef main
#include <assert.h>

int main(void)
{
    const int threads[] = {1, 2, 4, 8, 12};
    const int sizes[] = {1, 2, 9, 1024};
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
                for (int repeat = 0; repeat < 4; repeat++) {
                    EnIyi best = {values[0], 0};
                    double total = 0.0, total2 = 0.0;
                    #pragma omp parallel for num_threads(threads[ti]) \
                        reduction(+:total,total2) reduction(en_iyi:best) schedule(dynamic,1)
                    for (int k = 0; k < n; k++) {
                        total += values[k]; total2 += values[k]*values[k];
                        best = en_iyi_sec(best, (EnIyi){values[k], k});
                    }
                    assert(best.indeks == expected.indeks);
                    assert(best.deger == expected.deger);
                    assert(total == sum && total2 == sum2);
                    checks++;
                }
            }
        }
    }
    EnIyi identity = {-INFINITY, INT_MAX};
    EnIyi edge = {-INFINITY, 2};
    assert(en_iyi_sec(identity, edge).indeks == 2);
    assert(en_iyi_sec(edge, identity).indeks == 2);
    puts("Z3: eşitlik, negatif değerler, tek eleman, boş thread parçaları ve toplam kontrolleri geçti.");
    printf("Doğrulanan paralel koşu: %d\n", checks);
    return 0;
}
