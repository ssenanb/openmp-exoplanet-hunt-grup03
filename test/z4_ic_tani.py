"""Yalnızca tanı derlemesinde kullanılan sayaçlar ve sentetik sınır deneyleri."""
import math
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "kod"))
import lcb


def ekle(kod, isaret, parca):
    if kod.count(isaret) != 1:
        raise ValueError(f"Kaynak değişmiş, izleme noktası tekil değil: {isaret}")
    return kod.replace(isaret, parca + "\n    " + isaret)


def izle(kod, seri):
    # Yalnızca derleyicinin standart girdisine giden kopya. Sayım süreye katılmaz.
    if not seri:
        kod = ekle(kod, '#include "bench.h"', '#include "z3_ic_indirgeme.h"')
        kod = ekle(kod, "EnIyi en = { -INFINITY, INT_MAX };", """
    if (getenv("Z3_DIZI_TESTI")) z3_dizi(srd, nf, (int)(y->tic % 7));
""")
        kod = ekle(kod, "double P = 1.0 / (fmin * exp(k_en * lnadim));", """
    z3_kontrol((long long)y->tic, srd, nf, en.indeks, en.deger, k_en, top, top2);
""")
        kod = ekle(kod, "#pragma omp parallel if(nf >= IC_ESIK)", r"""
    int dis = omp_get_num_threads(), dis_id = omp_get_thread_num();
    int *ziyaret = calloc((size_t)nf, sizeof *ziyaret);
    if (!ziyaret) abort();
""")
        kod = ekle(kod, "Tampon yerel_tb = {", "int pay = 0;")
        kod = ekle(kod, "double P = 1.0 / (fmin * exp(k * lnadim));", r"""
            pay++;
            #pragma omp atomic update
            ziyaret[k]++;
""")
        kod = ekle(kod, "free(yerel_tb.S);", r"""
        fprintf(stderr, "IZ,%lld,%d,%d,%d,%d,%d,%d,%d\n",
                (long long)y->tic, nf, dis, dis_id, omp_get_num_threads(),
                omp_get_thread_num(), pay, omp_get_place_num());
""")
        kod = ekle(kod, "/* Fonksiyonun devamındaki son seri hesap", r"""
    for (int j = 0; j < nf; j++) {
        if (ziyaret[j] != 1) {
            fprintf(stderr, "TIC %lld k=%d ziyaret=%d\n", (long long)y->tic, j, ziyaret[j]);
            exit(3);
        }
    }
    free(ziyaret);
""")
        kod = ekle(kod, "en = en_iyi_sec(en,", r"""
        if (k == 0) fprintf(stderr, "IZ,R,%lld,%d\n", (long long)y->tic, omp_get_num_threads());
""")
    # Her TIC için seri SR dizisini kaydet, paralel SR dizisini doğrudan kıyasla.
    islem = r"""
    if (fwrite(sr, sizeof *sr, nf, iz_fp) != (size_t)nf) abort();
""" if seri else r"""
    double *beklenen = malloc((size_t)nf * sizeof *sr);
    if (!beklenen || fread(beklenen, sizeof *sr, nf, iz_fp) != (size_t)nf ||
        fgetc(iz_fp) != EOF || memcmp(beklenen, sr, (size_t)nf * sizeof *sr)) {
        fprintf(stderr, "TIC %lld spektrum eşleşmedi\n", (long long)y->tic);
        exit(4);
    }
    free(beklenen);
"""
    return ekle(kod, "/* Spektrum düzeltme:", r"""
    char yol[4096];
    int boy = snprintf(yol, sizeof yol, "%s/%lld.sr", getenv("IZ_DIZIN"), (long long)y->tic);
    if (boy < 0 || (size_t)boy >= sizeof yol) abort();
    FILE *iz_fp = fopen(yol, "IZ_MOD");
    if (!iz_fp) { perror(yol); exit(5); }
""".replace("IZ_MOD", "wb" if seri else "rb") + islem + """
    if (fclose(iz_fp)) abort();
""")


def yildiz(tic, gun, n):
    t = np.linspace(0, gun, n)
    f = 1 + np.random.default_rng(tic).normal(0, 0.001, n)
    f[np.abs((t % 0.53) - 0.22) < 0.022] -= 0.008
    f[[0, -1]] = 1
    return tic, 0, t, f


def ayikla(izler, beklenen, esik, ekip, sinir, *, isler=None, is_esik=0, z3_esik=0):
    ekipler = defaultdict(list)
    indirgeme = {}
    for satir in izler:
        alan = satir.split(",")
        if alan[1] == "R":
            if int(alan[2]) in indirgeme:
                raise ValueError(f"Yinelenen indirgeme kaydı: {satir}")
            indirgeme[int(alan[2])] = int(alan[3])
        else:
            tic, *veri = map(int, alan[1:])
            ekipler[tic].append(veri)
    if set(ekipler) != set(beklenen) or set(indirgeme) != set(beklenen):
        raise ValueError("TIC kayıtları eksik veya fazla")
    for tic, nf in beklenen.items():
        kayit = sorted(ekipler[tic], key=lambda x: x[4])
        _, dis, dis_id, ic, *_ = kayit[0]
        kosul = isler[tic] >= is_esik if is_esik else nf >= esik
        izin = ekip[1] if kosul else 1
        z3_izin = ekip[1] if nf >= z3_esik else 1
        if (dis != ekip[0] or ic > izin or len(kayit) != ic or
                any(k[:5] != [nf, dis, dis_id, ic, i] for i, k in enumerate(kayit)) or
                sum(k[5] for k in kayit) != nf):
            raise ValueError(f"TIC {tic}: hatalı ekip veya iş dağılımı {kayit}")
        if not 1 <= indirgeme[tic] <= z3_izin:
            raise ValueError(f"TIC {tic}: hatalı indirgeme boyutu")
        if sinir == dis * ekip[1] and (ic != izin or indirgeme[tic] != z3_izin):
            raise ValueError(f"TIC {tic}: beklenmeyen iç ekip veya indirgeme boyutu")
        # Dış ekibin diğer üyeleri de toplam sınırdan yer kullanır.
        if max(ic, indirgeme[tic]) + dis - 1 > sinir:
            raise ValueError("İş parçacığı sınırı aşıldı")
        yield dict(tic=tic, nf=nf, kosul=int(kosul), dis_id=dis_id, ic_gercek=ic,
                   indirgeme=indirgeme[tic], periyotlar="|".join(str(k[5]) for k in kayit),
                   yerler="|".join(str(k[6]) for k in kayit))


def ust_periyot(hedef):
    # 10 günlük tabanda floor sonucunu iki tam sayının ortasına yerleştir.
    ln = math.log1p(0.5 * (15 / 1440) / 10)
    return ("--pmax", str(0.5 * math.exp((hedef - 0.5) * ln)))


def z3_tani(deney, oku, kaydet):
    """Farklı yıldızlarda aynı anda yedi bağımsız indirgeme örneği."""
    adlar = ("sifir", "negatif", "son", "esit", "bir_ulp", "iptal", "farkli_olcek")
    veri = deney.dizin / "z3.lcb"
    yildizlar = [yildiz(301 + i, 10, 481) for i in range(len(adlar))]
    lcb.yaz(veri, yildizlar)
    satirlar = []
    for nf in (1, 2, 3, 7, 255, 256, 257, 1025):
        ek = ust_periyot(nf)
        ref, _ = deney.kos(veri, f"z3_seri_{nf}", iz=True, ek=ek)
        beklenen = {tic: nf for tic, *_ in yildizlar}
        if {int(r["tic"]): int(r["n_periyot"]) for r in oku(ref)} != beklenen:
            raise ValueError(f"Z3 için {nf} periyot üretilemedi")
        for dis, ic, sinir in ((1, 1, 1), (1, 4, 4), (2, 2, 4), (2, 3, 6), (2, 2, 2)):
            for tekrar in range(1, 4):
                ad = f"z3_{nf}_{dis}_{ic}_{sinir}_{tekrar}"
                _, izler = deney.kos(veri, ad, 256, ekip=(dis, ic), iz=True, ek=ek,
                                     sinir=sinir, z3_dizi=True)
                for r in ayikla(izler, beklenen, 256, (dis, ic), sinir):
                    satirlar.append(dict(kosu=ad, dizi=adlar[r["tic"] % 7], dis=dis,
                                         ic=ic, sinir=sinir, tekrar=tekrar, **r))
    kaydet(deney.dizin / "z3_tani.csv", satirlar)
    print(f"Z3 iç içe indirgeme: {len(satirlar)} kontrol geçti.")


def tani(deney, oku, kaydet, dogrula):
    ozet = []
    kosu = 0

    def paket(ad, yildizlar, hedef):
        nonlocal kosu
        yol = deney.dizin / (ad + ".lcb")
        lcb.yaz(yol, yildizlar)
        ek = ust_periyot(hedef)
        ref, _ = deney.kos(yol, ad + "_seri", iz=True, ek=ek)
        beklenen = {int(r["tic"]): int(r["n_periyot"]) for r in oku(ref)}
        if beklenen[yildizlar[0][0]] != hedef or len(beklenen) != len(yildizlar):
            raise ValueError(f"{ad}: sentetik sınır üretilemedi {beklenen}")

        def dene(esik, ekip=(2, 2), plan="static", sinir=None, ters=False):
            nonlocal kosu
            kosu += 1
            isim = f"{ad}_{kosu:03d}"
            sinir = sinir or ekip[0] * ekip[1]
            if ters:
                lcb.yaz(yol, yildizlar[::-1])
            cikti, izler = deney.kos(yol, isim, esik, None if ters else ref, ekip, plan,
                                     iz=True, ek=ek, sinir=sinir)
            if ters:
                dogrula(oku(ref)[::-1], oku(cikti))
                lcb.yaz(yol, yildizlar)
            for kayit in ayikla(izler, beklenen, esik, ekip, sinir):
                ozet.append(dict(kosu=isim, esik=esik, dis=ekip[0], ic=ekip[1],
                                 sinir=sinir, plan=plan, ters=int(ters), **kayit))
        return dene

    for nf in (255, 256, 257):
        dene = paket(f"sinir_{nf}", [yildiz(101, 10, 481)], nf)
        for esik in (128, 256, 512):
            dene(esik)

    # Aynı ızgarada farklı yoğunluk, ayrıca aynı pakette kısa ve uzun taban.
    karisik = [yildiz(201, 10, 481), yildiz(202, 10, 4801),
               yildiz(203, 8, 385), yildiz(204, 12, 5761)]
    dene = paket("karisik", karisik, 256)
    for ekip in ((1, 1), (1, 4), (2, 2), (4, 1)):
        for plan in ("static", "dynamic,1", "dynamic,8", "guided,8"):
            for ters in (False, True):
                dene(256, ekip, plan, ters=ters)
    # Aynı girdi ve aynı planla tekrar, ardından zorunlu seri iç ekip.
    for _ in range(4):
        dene(256, (2, 2), "dynamic,1")
    dene(256, (2, 2), sinir=2)
    kaydet(deney.dizin / "tani.csv", ozet)
    print(f"{kosu} koşu, {len(ozet)} yıldız kontrolü, "
          f"{sum(r['nf'] for r in ozet)} periyot. Tüm spektrumlar seriyle bit düzeyinde aynı.")
