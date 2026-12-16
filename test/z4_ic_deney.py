"""Sena'nın iç içe Z4 sürümünde ekip, eşik ve kaynak kullanımı deneyleri."""
import argparse
from dataclasses import dataclass
import math
import os
from statistics import median
from pathlib import Path

from z4_ic_esik import BAYRAKLAR, GIRDI, KOD, Deney, calistir, kaydet, oku
from z4_ic_tani import ayikla, ekle, lcb, ust_periyot, yildiz

DENEYLER = ("oran", "z3", "maliyet", "abonelik", "uyarlama")


def degistir(kod, eski, yeni):
    if kod.count(eski) != 1:
        raise ValueError(f"Kaynak değişmiş, deney noktası tekil değil: {eski}")
    return kod.replace(eski, yeni)


@dataclass(frozen=True)
class Varyant:
    z3: int = 0
    is_esik: int = 0

    @property
    def ad(self):
        return f"z3_{self.z3}_is_{self.is_esik}"

    def uygula(self, kod, iz):
        # Çağıran derleyiciye metni stdin üzerinden verir. Asıl dosya değişmez.
        if self.z3:
            kod = degistir(kod, "parallel for reduction(+:top,top2)",
                           f"parallel for if(nf >= {self.z3}) reduction(+:top,top2)")
        if self.is_esik:
            kod = degistir(kod, "if(nf >= IC_ESIK)",
                           f"if((int64_t)m * nf >= {self.is_esik}LL)")
        if iz:
            # Dış ekip üyeleri de iç ekibe katılır. İki kez sayılmazlar.
            kod = ekle(kod, "static void yildiz_ara(", "static int etkin, tepe;")
            kod = ekle(kod, "Tampon yerel_tb = {", """
            #pragma omp critical(z4_say)
            {
                etkin++;
                if (etkin > tepe) tepe = etkin;
            }
            """)
            kod = ekle(kod, "free(yerel_tb.S);", """
            #pragma omp critical(z4_say)
            { etkin--; }
            """)
            kod = ekle(kod, "csv_yaz(cikis, c, m);", r"""
            if (etkin != 0) abort();
            fprintf(stderr, "IZ,T,%d,%d\n", tepe, omp_get_num_places());
            """)
        return kod


def maliyet(d, p, tekrar):
    program = d.dizin / "ekip_maliyeti"
    calistir([d.args.cc, *BAYRAKLAR, "-pthread", "test/z4_ekip_maliyeti.c", "-o", program])
    dis, ic = 2, p // 2
    ortam = dict(os.environ, OMP_NUM_THREADS=f"{dis},{ic}", OMP_DYNAMIC="FALSE",
                 OMP_THREAD_LIMIT=str(p), OMP_PLACES=d.yerler, OMP_PROC_BIND="spread")
    ham, ozet = [], []
    for no in range(tekrar):
        sonuc = calistir([program, str(dis), str(ic), str(p)], env=ortam)
        for satir in sonuc.stdout.splitlines():
            bolge, tur, us = satir.split(",")
            ham.append(dict(surec=no + 1, bolge=bolge, tur=int(tur), sure_us=float(us)))
    kaydet(d.dizin / "maliyet_ham.csv", ham)
    for ad in ("dis", "ic", "ic_tek", "pthread_create", "pthread_create_join"):
        ilk = [r["sure_us"] for r in ham if r["bolge"] == ad and not r["tur"]]
        sicak = [r["sure_us"] for r in ham if r["bolge"] == ad and r["tur"]]
        if len(ilk) != tekrar or len(sicak) != tekrar * 31:
            raise ValueError("Ekip maliyeti örnekleri eksik")
        ozet.append(dict(bolge=ad, dis=dis, ic=ic, yer=p, surec=tekrar,
                         ilk_medyan_us=median(ilk), sonraki_medyan_us=median(sicak)))
        print(f"{ad}: ilk {median(ilk):.2f} µs, sonraki {median(sicak):.2f} µs")
    kaydet(d.dizin / "maliyet.csv", ozet)


def girdi_hazirla(d, g):
    if g != "mini":
        calistir(["make", "-C", "kod", g + ".lcb"])
        return KOD / (g + ".lcb"), ()
    yol = d.dizin / "mini.lcb"
    # Her tabanda iki farklı nokta yoğunluğu. İlk iki yıldız da iç ekip açabilir.
    boyutlar = [(10, 481), (10, 4801), (20, 961), (20, 9601),
                (5, 241), (5, 2401), (10, 961), (10, 2401)]
    lcb.yaz(yol, [yildiz(501 + i, gun, n) for i, (gun, n) in enumerate(boyutlar)])
    return yol, ust_periyot(256)


def kosullar(p, mini, esikler):
    # Her grubun ilk satırı aynı tabandır. Ortak koşular yalnız bir kez çalışır.
    taban = (2, p // 2, p, Varyant())
    oran = [(dis, p // dis, p, Varyant()) for dis in range(1, p+1) if p % dis == 0]
    z3 = (256, 384, 65536) if mini else (20000, 40000, 65536)
    isler = esikler or ((250000, 1000000) if mini else (100000000, 500000000))
    return {
        "oran": [taban] + [k for k in oran if k != taban],
        "z3": [taban] + [(2, p // 2, p, Varyant(z3=z)) for z in z3],
        "abonelik": [taban, (2, p, p, Varyant()), (2, p, 2*p, Varyant())],
        "uyarlama": [taban] + [(2, p // 2, p, Varyant(is_esik=w)) for w in isler],
    }


def ekipleri_izle(d, veri, ad, ayar, nf, isler, tekrar, iz_ozet):
    dis, ic = ayar["ekip"]
    v, sinir, p = ayar["varyant"], ayar["sinir"], d.args.butce
    tepeler, ic_sayilari, z3_sayilari = [], [], []
    for no in range(1, tekrar + 1):
        _, iz = d.kos(veri, f"{ad}_iz_{no}", iz=True, **ayar)
        (tepe, yer), = [tuple(map(int, s.split(",")[2:])) for s in iz
                        if s.startswith("IZ,T,")]
        if yer != p or not 1 <= tepe <= sinir:
            raise ValueError(f"Beklenmeyen yer sayısı veya etkin ekip: {yer}, {tepe}")
        kayit = list(ayikla([s for s in iz if not s.startswith("IZ,T,")],
                            nf, 256, (dis, ic), sinir, isler=isler,
                            is_esik=v.is_esik, z3_esik=v.z3))
        for r in kayit:
            iz_ozet.append(dict(kosu=ad, tekrar=no, tepe=tepe, katlama=isler[r["tic"]], **r))
        tepeler.append(tepe)
        ic_sayilari.append(sum(t["ic_gercek"] > 1 for t in kayit))
        z3_sayilari.append(sum(t["indirgeme"] > 1 for t in kayit))
    kaydet(d.dizin / "ekipler.csv", iz_ozet)
    return dict(tepe=max(tepeler), iz_tekrar=tekrar, asim_sayisi=sum(t > p for t in tepeler),
                ic_paralel=median(ic_sayilari), z3_paralel=median(z3_sayilari))


def karsilastir(d, g, gruplar, sonuc, iz_ozet):
    veri, ek = girdi_hazirla(d, g)
    ref, _ = d.kos(veri, f"{g}_seri", iz=True, ek=ek)
    satirlar = oku(ref)
    nf = {int(r["tic"]): int(r["n_periyot"]) for r in satirlar}
    isler = {int(r["tic"]): int(r["n_kullanilan"]) * int(r["n_periyot"]) for r in satirlar}
    if not nf or len(nf) != len(satirlar):
        raise ValueError("Yıldızlar eksik veya TIC tekrarlı")
    p = d.args.butce
    olcumler = {}
    for grup, kosular in gruplar.items():
        if grup not in d.args.deney:
            continue
        for k in kosular:
            dis, ic, sinir, v = k
            if k not in olcumler:
                ad = f"{g}_{dis}x{ic}_{sinir}_{v.ad}"
                print(ad, flush=True)
                ayar = dict(esik=256, ref=ref, ekip=(dis, ic), ek=ek, sinir=sinir, varyant=v)
                tekrar = 5 if "abonelik" in d.args.deney and k in gruplar["abonelik"] else 1
                iz = ekipleri_izle(d, veri, ad, ayar, nf, isler, tekrar, iz_ozet)
                d.kos(veri, ad, olc=True, **ayar)
                ham = oku(d.dizin / "bench.csv")
                r = ham[-1]
                sure = float(r["sure_s"])
                if (r["dogru"] != "1" or r["girdi"] != veri.name or int(r["p"]) != dis
                        or r["yontem"] != "ic_256_" + v.ad or not 0 < sure < math.inf):
                    raise ValueError(f"Ölçüm doğrulanamadı: {r}")
                olcumler[k] = dict(kosu=ad, ham_satir=len(ham)+1, girdi=g, dis=dis, ic=ic,
                                    sinir=sinir, yer=p, z3_esik=v.z3, is_esik=v.is_esik,
                                    yildiz=len(nf), **iz,
                                    medyan_s=sure, dogru=1)
                if d.args.istatistik:
                    from z4_istatistik import ozet
                    for tur, deger in enumerate(d.sureler):
                        d.ham_sure.append(dict(kosu=ad, girdi=g, tur=tur, isinma=int(tur == 0),
                                               sure_s=deger))
                    d.istatistik.append(dict(kosu=ad, girdi=g, bench_medyan_s=sure,
                                             **ozet(d.sureler[1:])))
                    kaydet(d.dizin / "sure_ham.csv", d.ham_sure)
                    kaydet(d.dizin / "istatistik.csv", d.istatistik)
            taban = olcumler[kosular[0]]["medyan_s"]
            fark = 100 * (olcumler[k]["medyan_s"] / taban - 1)
            sonuc.append(dict(deney=grup, **olcumler[k], sure_farki_yuzde=round(fark, 2)))
            kaydet(d.dizin / "deneyler.csv", sonuc)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    kaynak = p.add_mutually_exclusive_group()
    kaynak.add_argument("--dal", default="origin/sena", help="Git dalı veya sürümü")
    kaynak.add_argument("--kaynak", type=Path, help="Yerel Z4-A kaynağı")
    p.add_argument("--cc", default="gcc")
    p.add_argument("--istatistik", action="store_true",
                   help="Yerel oturumda ısınmayı ve beş hesap süresini ayrı kaydet (SciPy)")
    p.add_argument("--butce", type=int, default=4, help="Çift sayıda mantıksal işlemci")
    p.add_argument("--deney", choices=DENEYLER, nargs="+", default=DENEYLER)
    p.add_argument("--girdi", choices=("mini", *GIRDI), nargs="+", default=["mini"])
    p.add_argument("--is-esik", type=int, nargs="+", help="Katlama sayısı eşikleri")
    p.add_argument("--surec", type=int, default=7, help="Ekip maliyeti için bağımsız süreç sayısı")
    a = p.parse_args()
    mevcut = len(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else os.cpu_count()
    if a.butce < 4 or a.butce % 2 or (mevcut and a.butce > mevcut):
        p.error(f"Bütçe en az 4 ve çift olmalı, erişilebilir işlemci sayısı {mevcut}")
    if a.surec < 1 or any(not 0 < w < 2**63 for w in a.is_esik or []):
        p.error("Süreç sayısı ve iş eşikleri pozitif, eşikler 64 bit işaretli aralıkta olmalı")
    a.yerler = f"threads({a.butce})"
    if a.is_esik:
        a.is_esik = list(dict.fromkeys(a.is_esik))
    a.profil = set(a.deney) == {"maliyet"}
    if a.istatistik and a.profil:
        p.error("--istatistik için en az bir BLS deneyi seçin")
    if a.istatistik:
        try:
            import z4_istatistik  # Uzun koşudan önce SciPy kurulumunu denetle.
        except ImportError as hata:
            p.error(str(hata))
    d = Deney(a)
    d.ham_sure, d.istatistik = [], []
    if "maliyet" in a.deney:
        maliyet(d, a.butce, a.surec)
    if not a.profil:
        sonuc, izler = [], []
        for g in dict.fromkeys(a.girdi):
            gruplar = kosullar(a.butce, g == "mini", a.is_esik)
            karsilastir(d, g, gruplar, sonuc, izler)
        print(f"{len(oku(d.dizin / 'bench.csv'))} farklı ölçüm seri referansla uyumlu.")


if __name__ == "__main__":
    main()
