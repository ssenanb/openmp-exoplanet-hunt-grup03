# Ötegezegen avı: seri referans BLS ve veri üreticiler.
# Ortak ölçüm düzeneği ortak/bench.h (değiştirmeden) kullanılır.
CC      ?= gcc
CFLAGS  ?= -O3 -march=native -fopenmp -Wall -Wextra
BENCH   := ../ortak
PY      ?= python3
BIN     := ../bin
SENTETIK := ../veri/sentetik
GERCEK  := ../veri/gercek
REFERANS := ../sonuc/referans
# Python önbelleği de kaynak kod klasörünü kalabalıklaştırmasın.
export PYTHONPYCACHEPREFIX := $(abspath ../.cache/python)

PAKETLER := kucuk G1-ffi G2-karisik G3-uzun D-dogrulama
GIRDILER := $(addprefix $(SENTETIK)/,$(addsuffix .lcb,$(PAKETLER)))
GERCEKLER := $(addprefix $(SENTETIK)/,$(addsuffix _gercek.csv,$(PAKETLER)))
REFLER := $(addprefix $(REFERANS)/,$(addsuffix _seri.csv,kucuk G1-ffi G2-karisik G3-uzun))

all: $(BIN)/bls_seri $(BIN)/bls_paralel

# Eski make hedef adı kullanılabilir; çalıştırılabilir dosya bin/ altındadır.
bls_seri: $(BIN)/bls_seri

bls_paralel: $(BIN)/bls_paralel

$(BIN)/bls_seri: bls_seri.c $(BENCH)/bench.h | $(BIN)
	$(CC) $(CFLAGS) -I$(BENCH) -o $@ $< -lm

$(BIN)/bls_paralel: bls_paralel.c $(BENCH)/bench.h | $(BIN)
	$(CC) $(CFLAGS) -I$(BENCH) -o $@ $< -lm

$(BIN) $(SENTETIK) $(GERCEK) $(REFERANS):
	mkdir -p $@

# ---------------------------------------------------------------- sentetik girdiler
# Depoya konmaz; her makinede aynı tohumla aynı dosya üretilir.
veri: $(GIRDILER) $(GERCEKLER) $(SENTETIK)/D-dogrulama_toi.csv | $(GERCEK)

# Gruplanmış hedefler: paket veya etiket dosyası eksikse birlikte üretilir.
$(SENTETIK)/kucuk.lcb $(SENTETIK)/kucuk_gercek.csv &: | $(SENTETIK)
	$(PY) sentetik_uret.py --yildiz 6 --tohum 7 --kadans 10 -o $(SENTETIK)/kucuk.lcb --gercek $(SENTETIK)/kucuk_gercek.csv
$(SENTETIK)/G1-ffi.lcb $(SENTETIK)/G1-ffi_gercek.csv &: | $(SENTETIK)
	$(PY) sentetik_uret.py --yildiz 64 --tohum 11 --kadans 30 --sektor 1 -o $(SENTETIK)/G1-ffi.lcb --gercek $(SENTETIK)/G1-ffi_gercek.csv
$(SENTETIK)/G2-karisik.lcb $(SENTETIK)/G2-karisik_gercek.csv &: | $(SENTETIK)
	$(PY) sentetik_uret.py --yildiz 8 --tohum 3 -o $(SENTETIK)/G2-karisik.lcb --gercek $(SENTETIK)/G2-karisik_gercek.csv
$(SENTETIK)/G3-uzun.lcb $(SENTETIK)/G3-uzun_gercek.csv &: | $(SENTETIK)
	$(PY) sentetik_uret.py --yildiz 1 --tohum 5 --kadans 2 --sektor 3 -o $(SENTETIK)/G3-uzun.lcb --gercek $(SENTETIK)/G3-uzun_gercek.csv
$(SENTETIK)/D-dogrulama.lcb $(SENTETIK)/D-dogrulama_gercek.csv $(SENTETIK)/D-dogrulama_toi.csv &: | $(SENTETIK)
	$(PY) sentetik_uret.py --yildiz 240 --tohum 2026 -o $(SENTETIK)/D-dogrulama.lcb --gercek $(SENTETIK)/D-dogrulama_gercek.csv --toi $(SENTETIK)/D-dogrulama_toi.csv

# ---------------------------------------------------------------- seri referans çıktıları
ref: $(addprefix $(REFERANS)/,$(addsuffix _seri.csv,G1-ffi G2-karisik G3-uzun))

$(REFERANS)/%_seri.csv: $(SENTETIK)/%.lcb $(BIN)/bls_seri | $(REFERANS)
	OMP_NUM_THREADS=1 $(BIN)/bls_seri -i $< -o $@

# Hızlı duman testi: küçük küme + geri bulma özeti
dogrula: $(BIN)/bls_seri $(SENTETIK)/kucuk.lcb $(SENTETIK)/kucuk_gercek.csv | $(REFERANS)
	OMP_NUM_THREADS=1 $(BIN)/bls_seri -i $(SENTETIK)/kucuk.lcb -o $(REFERANS)/kucuk_seri.csv
	$(PY) degerlendir.py --aday $(REFERANS)/kucuk_seri.csv --gercek $(SENTETIK)/kucuk_gercek.csv

clean:
	rm -f $(BIN)/bls_seri $(BIN)/bls_paralel $(BIN)/*.o

temizle: clean
	# Gerçek veri dosyaları korunur; yalnız üretilen dosyalar temizlenir.
	rm -f $(GIRDILER) $(GERCEKLER) $(SENTETIK)/D-dogrulama_toi.csv $(REFLER)

.PHONY: all bls_seri bls_paralel veri ref dogrula clean temizle
