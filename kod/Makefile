# Ötegezegen avı: seri referans BLS ve veri üreticiler.
# Ortak ölçüm düzeneği ortak/bench.h (değiştirmeden) kullanılır.
CC      ?= gcc
CFLAGS  ?= -O3 -march=native -fopenmp -Wall -Wextra
BENCH   := ../ortak
PY      ?= python3

all: bls_seri

bls_seri: bls_seri.c $(BENCH)/bench.h
	$(CC) $(CFLAGS) -I$(BENCH) -o $@ $< -lm

bls_paralel_z4-1: bls_paralel_z4-1.c $(BENCH)/bench.h
	$(CC) $(CFLAGS) -DYONTEM_ADI=\"z4_nested\" -I$(BENCH) -o $@ $< -lm
	$(CC) $(CFLAGS) -I$(BENCH) -o $@ $< -lm

../.cache/z3/test_indirgeme_gcc: ../test/z3_indirgeme.c bls_paralel_z3.c $(BENCH)/bench.h
	mkdir -p ../.cache/z3
	$(CC) $(CFLAGS) -UNDEBUG -I$(BENCH) -o $@ $< -lm

test_z3: ../.cache/z3/test_indirgeme_gcc
	OMP_PROC_BIND=close OMP_PLACES=cores $<

bls_paralel: bls_paralel.c $(BENCH)/bench.h

bls_paralel_z1: bls_paralel_z1.c $(BENCH)/bench.h
	$(CC) $(CFLAGS) -I$(BENCH) -o $@ $< -lm

bls_paralel_z3: bls_paralel_z3.c $(BENCH)/bench.h
	$(CC) $(CFLAGS) -I$(BENCH) -o $@ $< -lm

../.cache/z3/test_indirgeme_gcc: ../test/z3_indirgeme.c bls_paralel_z3.c $(BENCH)/bench.h
	mkdir -p ../.cache/z3
	$(CC) $(CFLAGS) -UNDEBUG -I$(BENCH) -o $@ $< -lm

test_z3: ../.cache/z3/test_indirgeme_gcc
	OMP_PROC_BIND=close OMP_PLACES=cores $<

bls_paralel_z2: bls_paralel_z2.c $(BENCH)/bench.h
	$(CC) $(CFLAGS) -DYONTEM_ADI=\"ic_runtime\" -I$(BENCH) -o $@ $< -lm


bls_paralel_i1: bls_paralel_i1.c $(BENCH)/bench.h
	$(CC) $(CFLAGS) -fno-trapping-math -DYONTEM_ADI=\"z2_i1\" -I$(BENCH) -o $@ $< -lm


bls_paralel_i4: bls_paralel_i4.c $(BENCH)/bench.h
	$(CC) $(CFLAGS) -DYONTEM_ADI=\"z2_i4\" -I$(BENCH) -o $@ $< -lm


bls_paralel_z1: bls_paralel_z1.c $(BENCH)/bench.h
	$(CC) $(CFLAGS) -DYONTEM_ADI=\"z1_dis_static\" -I$(BENCH) -o $@ $< -lm


bls_paralel_z4_task: bls_paralel_z4_task.c $(BENCH)/bench.h
	$(CC) $(CFLAGS) -I$(BENCH) -o $@ $< -lm

# Teslim kaynağı Z4 Task uygulamasını içerir.
bls_paralel: bls_paralel.c bls_paralel_z4_task.c $(BENCH)/bench.h
	$(CC) $(CFLAGS) -I$(BENCH) -o $@ $< -lm

../.cache/z4-task/test_indirgeme: ../test/z4_task_indirgeme.c bls_paralel_z4_task.c $(BENCH)/bench.h
	mkdir -p ../.cache/z4-task
	$(CC) $(CFLAGS) -UNDEBUG -I$(BENCH) -o $@ $< -lm

test_z4_task: ../.cache/z4-task/test_indirgeme
	OMP_DYNAMIC=FALSE OMP_PROC_BIND=close OMP_PLACES=cores $<

test_z4_matrix: veri_z4_hizli bls_seri bls_paralel_z4_task
	$(PY) ../test/z4_dogruluk.py

test_z4_matrix_d: veri bls_seri bls_paralel_z4_task
	$(PY) ../test/z4_dogruluk.py --d

bls_paralel_i2: bls_paralel_i2.c $(BENCH)/bench.h
	$(CC) $(CFLAGS) -DLPT_SIRALA -DYONTEM_ADI=\"i2_lpt\" -I$(BENCH) -o $@ $< -lm

# Yerel deneyler, doğrudan bu çalışma ağacındaki Z4-A kaynağını kullanır.
Z4_IC_KAYNAK ?= bls_paralel_z4-1.c
Z4_IC_AYAR = --cc "$(CC)" --kaynak "$(Z4_IC_KAYNAK)"
Z4_GIRDI ?= G1-ffi G2-karisik G3-uzun

.PHONY: test_z4_ic test_z4_esik test_z4_deney test_z4_kaynak test_z4_tam
test_z4_ic:
	$(PY) ../test/z4_ic_esik.py $(Z4_IC_AYAR)

test_z4_esik:
	$(PY) ../test/z4_ic_esik.py $(Z4_IC_AYAR) --tara --girdi $(Z4_GIRDI)

test_z4_deney:
	$(PY) ../test/z4_ic_deney.py $(Z4_IC_AYAR) --istatistik

test_z4_kaynak:
	$(PY) ../test/z4_kaynak.py $(Z4_IC_AYAR)

# Süre ve kaynak ölçümleri aynı anda başlamasın.
test_z4_tam: test_z4_ic
	$(PY) ../test/z4_ic_deney.py $(Z4_IC_AYAR) --istatistik --girdi $(Z4_GIRDI)
	$(PY) ../test/z4_kaynak.py $(Z4_IC_AYAR) --girdi $(Z4_GIRDI)

I3_P ?= 4
.PHONY: test_i3 test_i3_d
test_i3: bls_seri bls_paralel_z4_task
	$(PY) ../test/i3_onbin.py --p $(I3_P)

test_i3_d: bls_seri bls_paralel_z4_task
	$(PY) ../test/i3_onbin.py --tam --p $(I3_P)

# ---------------------------------------------------------------- sentetik girdiler
# Depoya konmaz; her makinede aynı tohumla aynı dosya üretilir.
veri: kucuk.lcb G1-ffi.lcb G2-karisik.lcb G3-uzun.lcb D-dogrulama.lcb

veri_z4_hizli: kucuk.lcb G1-ffi.lcb G2-karisik.lcb G3-uzun.lcb

kucuk.lcb:          # geliştirme için, birkaç saniye
	$(PY) sentetik_uret.py --yildiz 6 --tohum 7 --kadans 10 -o $@ --gercek kucuk_gercek.csv
G1-ffi.lcb:         # 64 kısa yıldız (30 dk FFI, 1 sektör)
	$(PY) sentetik_uret.py --yildiz 64 --tohum 11 --kadans 30 --sektor 1 -o $@ --gercek G1-ffi_gercek.csv
G2-karisik.lcb:     # 8 yıldız, karışık kadans ve sektör sayısı
	$(PY) sentetik_uret.py --yildiz 8 --tohum 3 -o $@ --gercek G2-karisik_gercek.csv
G3-uzun.lcb:        # tek uzun yıldız (2 dk, 3 sektör)
	$(PY) sentetik_uret.py --yildiz 1 --tohum 5 --kadans 2 --sektor 3 -o $@ --gercek G3-uzun_gercek.csv
D-dogrulama.lcb:    # 240 yıldız, geri bulma oranı ve katalog provası için
	$(PY) sentetik_uret.py --yildiz 240 --tohum 2026 -o $@ --gercek D-dogrulama_gercek.csv --toi D-dogrulama_toi.csv

# ---------------------------------------------------------------- seri referans çıktıları
ref: bls_seri G1-ffi.lcb G2-karisik.lcb G3-uzun.lcb
	./bls_seri -i G1-ffi.lcb -o G1-ffi_seri.csv
	./bls_seri -i G2-karisik.lcb -o G2-karisik_seri.csv
	./bls_seri -i G3-uzun.lcb -o G3-uzun_seri.csv

# Hızlı duman testi: küçük küme + geri bulma özeti
dogrula: bls_seri kucuk.lcb
	./bls_seri -i kucuk.lcb -o kucuk_seri.csv
	$(PY) degerlendir.py --aday kucuk_seri.csv --gercek kucuk_gercek.csv

clean:
	rm -f bls_seri bls_paralel bls_paralel_z1 bls_paralel_z2 bls_paralel_z3 \
		bls_paralel_i1 bls_paralel_i2 bls_paralel_i4 bls_paralel_z4-1 bls_paralel_z4_task \
		../.cache/z3/test_indirgeme_gcc ../.cache/z4-task/test_indirgeme *.o

temizle: clean
	rm -f *.lcb *_gercek.csv *_toi.csv *_seri.csv

.PHONY: all bls_paralel bls_paralel_z1 bls_paralel_z2 bls_paralel_i1 bls_paralel_i2 bls_paralel_i4 bls_paralel_z3 bls_paralel_z4-1 bls_paralel_z4_task test_z3 test_z4_task test_z4_matrix test_z4_matrix_d veri veri_z4_hizli ref dogrula clean temizle
