# Depo kökünden: make -C kod yardim
.DEFAULT_GOAL := all
.DELETE_ON_ERROR:

ifeq ($(origin CC),default)
CC := gcc
endif
CC      ?= gcc
CFLAGS  ?= -O3 -march=native -Wall -Wextra
# Birim testlerinde hata ayıklama bilgisi ve etkin assert kontrolleri.
TEST_CFLAGS ?= -Og -g -Wall -Wextra
OPENMP  ?= -fopenmp
BENCH   := ../ortak
PY      ?= python3

PROGRAMLAR := bls_seri bls_paralel bls_paralel_birlesik bls_paralel_z1 bls_paralel_z2 bls_paralel_z3 \
              bls_paralel_z4-1 bls_paralel_z4_task bls_paralel_i1 bls_paralel_i2 bls_paralel_i4
Z3_TEST := ../.cache/z3/test_indirgeme_gcc
Z4_TEST := ../.cache/z4-task/test_indirgeme
G_KUMELERI := G1-ffi G2-karisik G3-uzun
KUMELER := kucuk $(G_KUMELERI) D-dogrulama

.PHONY: all tumu yardim test test_z3 test_z4_task test_z4_matrix test_z4_matrix_d
.PHONY: veri veri_z4_hizli ref dogrula clean temizle

# Ödevdeki varsayılan seri derlemeyi koru.
all: bls_seri
tumu: $(PROGRAMLAR)

yardim:
	@printf '%s\n' \
	  'make -C kod HEDEF    (derleyici değiştirirken ör. make -C kod -B tumu CC=clang)' \
	  'all / tumu           Seri referansı / tüm uygulamaları derle' \
	  'Tekil hedefler       $(PROGRAMLAR)' \
	  'veri_z4_hizli / veri Küçük ve G girdilerini / ayrıca D kümesini üret' \
	  'ref / dogrula        G1–G3 seri çıktılarını üret / küçük kümede seri sonucu değerlendir' \
	  'test                 İndirgemeleri ve tüm paralel sürümleri küçük kümede doğrula' \
	  'test_z3 / test_z4_task                  İndirgeme testleri' \
	  'test_z4_matrix / test_z4_matrix_d       Görev tabanlı doğruluk matrisi (D hariç / dahil)' \
	  'test_z4_ic / test_z4_esik               İç içe paralellik doğrulaması / eşik taraması (ör. Z4_ESIK=256)' \
	  'test_z4_deney / test_z4_kaynak          Küçük deneyler / kaynak ölçümleri' \
	  'test_z4_tam                             G1–G3 deneyleri (ör. Z4_GIRDI=G1-ffi)' \
	  'test_i3 / test_i3_d                     Binleme deneyi (küçük / D, I3_P=4)' \
	  'clean / temizle      Derleme çıktılarını / ayrıca üretilen sentetik veri ve referansları sil'

# Ölçüm etiketleri ve yalnız ilgili sürüme ait seçenekler.
bls_paralel_z1:   private EK := -DYONTEM_ADI=\"z1_dis_static\"
bls_paralel_z2:   private EK := -DYONTEM_ADI=\"ic_runtime\"
bls_paralel_z4-1: private EK := -DYONTEM_ADI=\"z4_nested\"
bls_paralel_i1:   private EK := -fno-trapping-math -DYONTEM_ADI=\"z2_i1\"
bls_paralel_i2:   private EK := -DLPT_SIRALA -DYONTEM_ADI=\"i2_lpt\"
bls_paralel_i4:   private EK := -DYONTEM_ADI=\"z2_i4\"

DERLE = $(CC) $(CPPFLAGS) -I$(BENCH) $(1) $(OPENMP) $(EK) $(LDFLAGS) -o $@ $< $(LDLIBS) -lm
$(PROGRAMLAR): %: %.c $(BENCH)/bench.h Makefile
	$(call DERLE,$(CFLAGS))

$(Z3_TEST) $(Z4_TEST): private EK := -UNDEBUG
$(Z3_TEST): ../test/z3_indirgeme.c bls_paralel_z3.c $(BENCH)/bench.h Makefile
	mkdir -p $(@D)
	$(call DERLE,$(TEST_CFLAGS))

$(Z4_TEST): ../test/z4_task_indirgeme.c bls_paralel_z4_task.c $(BENCH)/bench.h Makefile
	mkdir -p $(@D)
	$(call DERLE,$(TEST_CFLAGS))

test_z3: $(Z3_TEST)
	OMP_DYNAMIC=FALSE OMP_PROC_BIND=close OMP_PLACES=cores $<

test_z4_task: $(Z4_TEST)
	OMP_DYNAMIC=FALSE OMP_PROC_BIND=close OMP_PLACES=cores $<

# Her sürümü aynı seri çıktı ile karşılaştır.
test: tumu test_z3 test_z4_task kucuk.lcb
	@set -eu; dizin=$$(mktemp -d); trap 'rm -rf "$$dizin"' EXIT; \
	export OMP_DYNAMIC=FALSE OMP_NUM_THREADS=2; \
	./bls_seri -i kucuk.lcb -o "$$dizin/seri.csv"; \
	for surum in $(filter-out bls_seri,$(PROGRAMLAR)); do \
	    echo "Doğrulanıyor: $$surum"; \
	    ./$$surum -i kucuk.lcb -o "$$dizin/aday.csv" --ref "$$dizin/seri.csv"; \
	done

test_z4_matrix: veri_z4_hizli bls_seri bls_paralel_z4_task
	$(PY) ../test/z4_dogruluk.py

test_z4_matrix_d: veri bls_seri bls_paralel_z4_task
	$(PY) ../test/z4_dogruluk.py --d

# Yerel deneyler, doğrudan bu çalışma ağacındaki Z4-A kaynağını kullanır.
Z4_IC_KAYNAK ?= bls_paralel_z4-1.c
Z4_IC_AYAR = --cc "$(CC)" --kaynak "$(Z4_IC_KAYNAK)"
Z4_GIRDI ?= $(G_KUMELERI)
Z4_ESIK ?=

.PHONY: test_z4_ic test_z4_esik test_z4_deney test_z4_kaynak test_z4_tam
test_z4_ic:
	$(PY) ../test/z4_ic_esik.py $(Z4_IC_AYAR)

test_z4_esik:
	$(PY) ../test/z4_ic_esik.py $(Z4_IC_AYAR) --tara --girdi $(Z4_GIRDI) $(if $(Z4_ESIK),--esik $(Z4_ESIK))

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

# Aynı çağrıda üretilen girdiler ve etiketler.
veri: veri_z4_hizli D-dogrulama.lcb D-dogrulama_gercek.csv D-dogrulama_toi.csv
veri_z4_hizli: $(addsuffix .lcb,kucuk $(G_KUMELERI)) $(addsuffix _gercek.csv,kucuk $(G_KUMELERI))

URET = $(PY) sentetik_uret.py -o $(1).lcb --gercek $(1)_gercek.csv
kucuk.lcb kucuk_gercek.csv &: sentetik_uret.py lcb.py
	$(call URET,kucuk) --yildiz 6 --tohum 7 --kadans 10
G1-ffi.lcb G1-ffi_gercek.csv &: sentetik_uret.py lcb.py
	$(call URET,G1-ffi) --yildiz 64 --tohum 11 --kadans 30 --sektor 1
G2-karisik.lcb G2-karisik_gercek.csv &: sentetik_uret.py lcb.py
	$(call URET,G2-karisik) --yildiz 8 --tohum 3
G3-uzun.lcb G3-uzun_gercek.csv &: sentetik_uret.py lcb.py
	$(call URET,G3-uzun) --yildiz 1 --tohum 5 --kadans 2 --sektor 3
D-dogrulama.lcb D-dogrulama_gercek.csv D-dogrulama_toi.csv &: sentetik_uret.py lcb.py
	$(call URET,D-dogrulama) --yildiz 240 --tohum 2026 --toi D-dogrulama_toi.csv

ref: bls_seri $(addsuffix .lcb,$(G_KUMELERI))
	@set -e; for g in $(G_KUMELERI); do ./bls_seri -i $$g.lcb -o "$${g}_seri.csv"; done

dogrula: bls_seri kucuk.lcb kucuk_gercek.csv
	./bls_seri -i kucuk.lcb -o kucuk_seri.csv
	$(PY) degerlendir.py --aday kucuk_seri.csv --gercek kucuk_gercek.csv

clean:
	$(RM) $(PROGRAMLAR) $(Z3_TEST) $(Z4_TEST)

temizle: clean
	$(RM) $(addsuffix .lcb,$(KUMELER)) $(addsuffix _gercek.csv,$(KUMELER)) \
	      D-dogrulama_toi.csv $(addsuffix _seri.csv,kucuk $(G_KUMELERI))
