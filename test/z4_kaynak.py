"""Z4-A iş dağılımı, Z4-A ve Z4-B tamponları ve süreç başına tepe RSS."""
import argparse
from collections import defaultdict
import hashlib
import math
import os
from pathlib import Path
from statistics import mean, median

from z4_ic_deney import degistir, girdi_hazirla
from z4_ic_esik import BAYRAKLAR, GIRDI, KOD, Deney, calistir, dogrula, kaydet, oku
from z4_ic_tani import ekle


def dis_dongu(kod):
    bas = "#pragma omp parallel for schedule(guided)"
    kod = degistir(kod, bas, """
    #pragma omp parallel
    {
        if (omp_get_num_threads() != ekip) abort();
        Kaynak *kayit = dis_kayit + omp_get_thread_num();
        #pragma omp for schedule(guided) nowait""")
    return degistir(kod, "yildiz_ara(&is->y[k], is->a, &is->c[k]);", """
        {
            double cpu = islemci(), basla = an();
            yildiz_ara(&is->y[k], is->a, &is->c[k]);
            kayit->aktif += an() - basla;
            kayit->cpu += islemci() - cpu;
            kayit->yildiz++;
            kayit->periyot += is->c[k].n_periyot;
        }
        double bekle = an();
        #pragma omp barrier
        kayit->bekleme = an() - bekle;
    }""")


def ic_dongu(kod):
    kod = ekle(kod, "Tampon yerel_tb = {", """
        Kaynak *kisi = hucre(c);
        kisi->dis = omp_get_ancestor_thread_num(1);
        double ayir = an();""")
    kod = ekle(kod, "if (yerel_tb.S == NULL", """
        kaydet_tampon(kisi, nbmax + kmax + 2, an() - ayir);""")
    kod = degistir(kod, "#pragma omp for schedule(runtime)", """
        int adet = 0;
        double cpu = islemci(), basla = an();
        #pragma omp for schedule(runtime) nowait""")
    kod = ekle(kod, "double P = 1.0 / (fmin * exp(k * lnadim));", "adet++;")
    return ekle(kod, "free(yerel_tb.S);", """
        double bitis = an();
        kisi->cpu = islemci() - cpu;
        double bekle = an();
        #pragma omp barrier
        kisi->bekleme = an() - bekle;
        kisi->aktif = bitis - basla;
        kisi->periyot = adet;""")


def gorevler(kod):
    kod = ekle(kod, "#pragma omp single", """
        if (omp_get_num_threads() != ekip) abort();""")
    kod = ekle(kod, "Tampon yerel = {", """
        Kaynak *kisi = hucre(c);
        kisi->dis = -1;
        double ayir = an();""")
    kod = ekle(kod, "int bas = blok * blok_boyu;", """
        kaydet_tampon(kisi, nbmax + kmax + 2, an() - ayir);
        if (!yerel.S || !yerel.C) abort();
        double basla = an();""")
    return ekle(kod, "free(yerel.S);", """
        kisi->aktif += an() - basla;
        kisi->periyot += son - bas;""")


def derle(d, kod, mimari, iz):
    # Kaynakta yalnız derleyiciye iletilen kopya değişir.
    kod = ekle(kod, "static void yildiz_ara(", '#include "z4_kaynak.h"')
    if iz:
        kod = ekle(kod, "Aday *c = calloc(m, sizeof *c);", "if (m < 1) abort();")
        kod = ekle(kod, "Is is = { y, m, &a, c };", "hazirla(c, m);")
        kod = gorevler(kod) if mimari == "task" else ic_dongu(dis_dongu(kod))
    kod = ekle(kod, "csv_yaz(cikis, c, m);", "yaz_kaynak(c, m);" if iz else "yaz_tepe();")
    kod = ekle(kod, "Is is = { y, m, &a, c };", """
        if (omp_get_num_places() != omp_get_thread_limit()) {
            fprintf(stderr, "Beklenen sayıda OpenMP yeri ayrılamadı\\n");
            return 3;
        }""")
    yol = d.dizin / (mimari + ("_iz" if iz else "_rss"))
    flags = ["-DKAYNAK_IZLE"] if iz else []
    if mimari == "nested":
        flags.append("-DKAYNAK_NESTED")
    sonuc = calistir([d.args.cc, *BAYRAKLAR, "-Itest", *flags, "-x", "c", "-",
                      "-o", yol, "-lm"], input=kod)
    if sonuc.stderr:
        print(sonuc.stderr)
    return yol


def denge(degerler):
    ort = mean(degerler)
    return dict(en_az_aktif_s=min(degerler), en_cok_aktif_s=max(degerler),
                aktif_fark_s=max(degerler)-min(degerler),
                tepe_bolu_ortalama=max(degerler)/ort if ort else None)


def cozumle(satirlar, nf, bilgi, dis, ic):
    task = bilgi["mimari"] == "task"
    icler, dislar = defaultdict(list), {}
    for satir in satirlar:
        a = satir.split(",")
        if a[0] == "DIS" and not task:
            j, y, n = map(int, a[1:4])
            if j in dislar:
                raise ValueError("Tekrarlı dış ekip kaydı")
            dislar[j] = dict(**bilgi, dis_id=j, yildiz=y, periyot=n,
                             aktif_s=float(a[4]), bekleme_s=float(a[5]), cpu_s=float(a[6]))
        elif a[0] == "IS":
            tic, ust, j, n, cift, bayt = map(int, a[1:7])
            sureler = list(map(float, a[7:]))
            if (tic not in nf or n < 0 or cift < 1 or bayt <= 0 or len(sureler) != 4
                    or any(x < 0 or not math.isfinite(x) for x in sureler)):
                raise ValueError(f"Hatalı kayıt {satir}")
            icler[tic].append(dict(**bilgi, tic=tic, dis_id=None if task else ust,
                                   uye=j, periyot=n, tampon_cifti=cift, toplam_bayt=bayt,
                                   ayirma_us=sureler[0]*1e6, aktif_s=sureler[1],
                                   bekleme_s=None if task else sureler[2],
                                   cpu_s=None if task else sureler[3]))
    if set(icler) != set(nf) or (not task and set(dislar) != set(range(dis))):
        raise ValueError("Yıldız veya ekip kaydı eksik")
    yildizlar = []
    for tic, isler in icler.items():
        uyeler = {r["uye"] for r in isler}
        if len(uyeler) != len(isler) or sum(r["periyot"] for r in isler) != nf[tic]:
            raise ValueError(f"TIC {tic} periyot dağılımı yanlış")
        if task:
            if not uyeler <= set(range(dis)):
                raise ValueError("Task ekip boyutu geçersiz")
            continue
        ust = isler[0]["dis_id"]
        if (ust not in dislar or any(r["dis_id"] != ust or r["tampon_cifti"] != 1 for r in isler)
                or uyeler != set(range(ic if nf[tic] >= 256 else 1))):
            raise ValueError(f"TIC {tic} iç ekip boyutu geçersiz")
        yildizlar.append(dict(**bilgi, tic=tic, dis_id=ust, ic_gercek=len(isler), periyot=nf[tic],
                              **denge([r["aktif_s"] for r in isler]),
                              bekleme_toplam_s=sum(r["bekleme_s"] for r in isler)))
    for j, kayit in dislar.items():
        secim = [r for r in yildizlar if r["dis_id"] == j]
        if (len(secim) != kayit["yildiz"] or sum(r["periyot"] for r in secim) != kayit["periyot"]
                or not all(math.isfinite(kayit[x]) and kayit[x] >= 0
                           for x in ("aktif_s", "bekleme_s", "cpu_s"))):
            raise ValueError("Dış ekip yükleri iç kayıtlarla uyuşmuyor")
    isler = [r for grup in icler.values() for r in grup]
    cift = sum(r["tampon_cifti"] for r in isler)
    us = sum(r["ayirma_us"] for r in isler)
    ozet = dict(**bilgi, yildiz=len(nf), periyot=sum(nf.values()), tampon_cifti=cift,
                toplam_bayt=sum(r["toplam_bayt"] for r in isler), ayirma_us=us,
                cift_basina_us=us/cift)
    return list(dislar.values()), isler, yildizlar, ozet


def ekipler(p):
    # 1, 2, 4, ... ve bütçe. İki dış üye ile iç büyümeyi ayrı gözle.
    for sinir in sorted({1 << i for i in range(p.bit_length())} | {p}):
        dis = 1 if sinir == 1 else 2
        yield "nested", dis, sinir // dis
        yield "task", sinir, 1
    if p >= 4:
        yield "nested", 1, p
        yield "nested", p, 1


def calisma(d, derlemeler, tablolar, g):
    veri, ek = girdi_hazirla(d, g)
    ref = d.kos(veri, g + "_seri", ek=ek)
    seri = oku(ref)
    nf = {int(r["tic"]): int(r["n_periyot"]) for r in seri}
    beklenen = {"mini": 8, "G1-ffi": 64, "G2-karisik": 8, "G3-uzun": 1}
    if len(nf) != len(seri) or len(nf) != beklenen[g]:
        raise ValueError("Beklenmeyen yıldız sayısı")
    for mimari, dis, ic in ekipler(d.args.butce):
        sinir = dis * ic
        ad = f"{g}_{mimari}_{dis}x{ic}"
        bilgi = dict(girdi=g, mimari=mimari, sinir=sinir, dis=dis, ic=ic)
        print(ad, flush=True)
        ortam = dict(os.environ, OMP_NUM_THREADS=f"{dis},{ic}" if mimari == "nested" else str(dis),
                     OMP_THREAD_LIMIT=str(sinir), OMP_PLACES=f"threads({sinir})",
                     OMP_PROC_BIND="spread", OMP_DYNAMIC="FALSE", OMP_SCHEDULE="static")

        def kos(iz, etiket):
            cikti = d.dizin / (ad + etiket + ".csv")
            sonuc = calistir([derlemeler[mimari, iz], "-i", veri, "-o", cikti,
                              "--ref", ref, *ek], env=ortam)
            dogrula(seri, oku(cikti))
            return sonuc.stderr.splitlines()

        satirlar = kos(True, "_iz")
        dislar, isler, yildizlar, tampon = cozumle(satirlar, nf, bilgi, dis, ic)
        tablolar["dis_yuk"].extend(dislar)
        tablolar["periyot_yuk"].extend(isler)
        tablolar["ic_denge"].extend(yildizlar)
        if dislar:
            tablolar["dis_denge"].append(dict(**bilgi, **denge([r["aktif_s"] for r in dislar]),
                                               bekleme_toplam_s=sum(r["bekleme_s"] for r in dislar)))
        tepeler = []
        for no in range(1, d.args.bellek_tekrar + 1):
            satirlar = kos(False, f"_rss_{no}")
            (_, kaynak, kib), = [s.split(",") for s in satirlar if s.startswith("RSS,")]
            if int(kib) <= 0:
                raise ValueError("Geçersiz tepe RSS")
            tepeler.append(int(kib))
            tablolar["bellek_ham"].append(dict(**bilgi, tekrar=no, kaynak=kaynak, tepe_kib=kib))
        tablolar["bellek"].append(dict(**tampon, tekrar=len(tepeler), medyan_tepe_kib=median(tepeler),
                                      en_buyuk_tepe_kib=max(tepeler), dogru=1))
        for tablo, veriler in tablolar.items():
            if veriler:
                kaydet(d.dizin / (tablo + ".csv"), veriler)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    secim = p.add_mutually_exclusive_group()
    secim.add_argument("--dal", default="origin/sena")
    secim.add_argument("--kaynak", type=Path)
    p.add_argument("--task", type=Path, default=KOD / "bls_paralel_z4_task.c")
    p.add_argument("--cc", default="gcc")
    p.add_argument("--butce", type=int, default=4, help="1 veya çift sayıda mantıksal işlemci")
    p.add_argument("--girdi", choices=("mini", *GIRDI), nargs="+", default=["mini"])
    p.add_argument("--bellek-tekrar", type=int, default=3, help="Ayrı RSS süreç sayısı")
    a = p.parse_args()
    mevcut = len(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else os.cpu_count()
    if a.butce < 1 or (a.butce > 1 and a.butce % 2) or (mevcut and a.butce > mevcut):
        p.error(f"Bütçe 1 veya çift olmalı, erişilebilir işlemci sayısı {mevcut}")
    if a.bellek_tekrar < 1:
        p.error("En az bir RSS ölçümü gerekli")
    a.profil = False
    a.yerler = "threads(sinir)"
    d = Deney(a)
    task = a.task.read_text(encoding="utf-8")
    ortam = oku(d.dizin / "ortam.csv")[0]
    ortam.update(task=a.task.name, task_sha256=hashlib.sha256(task.encode()).hexdigest(),
                 butce=a.butce, plan="static", bellek_tekrar=a.bellek_tekrar)
    kaydet(d.dizin / "ortam.csv", [ortam])
    derlemeler = {(m, iz): derle(d, k, m, iz)
                  for m, k in (("nested", d.kod), ("task", task)) for iz in (True, False)}
    tablolar = defaultdict(list)
    for g in dict.fromkeys(a.girdi):
        calisma(d, derlemeler, tablolar, g)
    print(f"{len(tablolar['bellek'])} düzen ve {len(tablolar['bellek_ham'])} RSS ölçümü seriyle uyumlu.")


if __name__ == "__main__":
    main()
