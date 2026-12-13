"""İç içe Z4 için karar, doğruluk ve isteğe bağlı eşik deneyleri."""
import argparse
import csv
import hashlib
import math
import os
from pathlib import Path
import subprocess
import tempfile

KOK = Path(__file__).resolve().parents[1]
KOD = KOK / "kod"
KAYNAK = "kod/bls_paralel_z4-1.c"
GIRDI = ("G1-ffi", "G2-karisik", "G3-uzun")
ESIKLER = (0, 64, 128, 256, 512, 1024, 16384, 20000, 40000, 65536)
BAYRAKLAR = ["-O3", "-march=native", "-fopenmp", "-Wall", "-Wextra", "-Iortak"]


def calistir(komut, **ayar):
    sonuc = subprocess.run(komut, cwd=KOK, capture_output=True, text=True, **ayar)
    if sonuc.returncode:
        raise RuntimeError(f"{komut}\n{sonuc.stdout}\n{sonuc.stderr}")
    return sonuc


def oku(yol):
    with yol.open(encoding="utf-8", newline="") as dosya:
        return list(csv.DictReader(dosya))


def kaydet(yol, satirlar):
    with yol.open("w", encoding="utf-8", newline="") as dosya:
        yaz = csv.DictWriter(dosya, fieldnames=list(satirlar[0]))
        yaz.writeheader()
        yaz.writerows(satirlar)


def dogrula(referans, cikti):
    # --ref denetimine ek olarak sıra, tüm sütunlar ve SDE=7 kararı.
    if not referans or len(cikti) != len(referans):
        raise ValueError("Yıldız sayısı uyuşmuyor")
    for a, b in zip(referans, cikti):
        fark = [k for k in a if k != "sde" and a[k] != b.get(k)]
        x, y = float(a["sde"]), float(b["sde"])
        if fark or not abs(x - y) < 1e-3 or (x >= 7) != (y >= 7):
            raise ValueError(f"TIC {a['tic']}: farklı sütunlar {fark}, SDE {x}, {y}")


class Deney:
    def __init__(self, args):
        self.args = args
        self.yerler = getattr(args, "yerler", "cores")
        kok = KOK / ".cache/z4-ic-esik"
        kok.mkdir(parents=True, exist_ok=True)
        self.dizin = Path(tempfile.mkdtemp(dir=kok))
        print("Deney dizini", self.dizin, flush=True)
        if args.profil:
            self.kod = ""
            surum = "yalnız ekip maliyeti" if hasattr(args, "deney") else "yalnız seri"
        elif args.kaynak:
            self.kod = args.kaynak.read_text(encoding="utf-8")
            surum = str(args.kaynak.resolve())
        else:
            surum = calistir(["git", "rev-parse", "--verify", args.dal + "^{commit}"]).stdout.strip()
            self.kod = calistir(["git", "show", f"{surum}:{KAYNAK}"]).stdout
        self.seri = (KOD / "bls_seri.c").read_text(encoding="utf-8")
        self.derlemeler = {}
        bilgi = dict(kaynak=surum, sha256=hashlib.sha256(self.kod.encode()).hexdigest() if self.kod else "",
                     seri_sha256=hashlib.sha256(self.seri.encode()).hexdigest(),
                     derleyici=calistir([args.cc, "--version"]).stdout.splitlines()[0],
                     bayraklar=" ".join(BAYRAKLAR), places=self.yerler, bind="spread", dynamic="FALSE")
        kaydet(self.dizin / "ortam.csv", [bilgi])

    def derle(self, esik=None, iz=False, varyant=None):
        anahtar = (esik, iz, varyant)
        if anahtar not in self.derlemeler:
            kaynak = self.seri if esik is None else self.kod
            ad = "seri" if esik is None else f"ic_{esik}"
            if varyant:
                ad += "_" + varyant.ad
            ek = [] if esik is None else [f"-DIC_ESIK={esik}", f'-DYONTEM_ADI="{ad}"']
            if iz:
                from z4_ic_tani import izle
                ek.append("-Itest")
                kaynak = izle(kaynak, esik is None)
                ad += "_iz"
            if varyant:
                kaynak = varyant.uygula(kaynak, iz)
            if getattr(self.args, "istatistik", False) and not iz and esik is not None:
                from z4_istatistik import zamanla
                kaynak = zamanla(kaynak)
            yol = self.dizin / ad
            komut = [self.args.cc, *BAYRAKLAR, *ek, "-x", "c", "-", "-o", yol, "-lm"]
            sonuc = calistir(komut, input=kaynak)
            if sonuc.stderr:
                print(sonuc.stderr)
            self.derlemeler[anahtar] = yol
        return self.derlemeler[anahtar]

    def kos(self, veri, ad, esik=None, ref=None, ekip=(1, 1), plan="static",
            iz=False, ek=(), olc=False, sinir=None, z3_dizi=False, varyant=None):
        dis, ic = ekip
        sinir = sinir or dis * ic
        ham = self.dizin / "bench.csv"
        ortam = dict(os.environ, OMP_NUM_THREADS=f"{dis},{ic}", OMP_DYNAMIC="FALSE",
                     OMP_THREAD_LIMIT=str(sinir), OMP_PLACES=self.yerler, OMP_PROC_BIND="spread",
                     OMP_SCHEDULE=plan, BENCH_CSV=str(ham), IZ_DIZIN=str(self.dizin))
        ortam.pop("Z3_DIZI_TESTI", None)
        if z3_dizi:
            if not iz or ref or esik is None:
                raise ValueError("Yapay spektrum yalnızca Z3 tanısında kullanılabilir")
            ortam["Z3_DIZI_TESTI"] = "1"
        cikti = self.dizin / (ad + ".csv")
        komut = [self.derle(esik, iz, varyant), "-i", veri, "-o", cikti, *ek]
        if ref:
            komut.extend(["--ref", ref])
        if olc:
            if iz:
                raise ValueError("İzleme derlemesiyle süre ölçülemez")
            komut.append("--olc")
        sonuc = calistir(komut, env=ortam)
        if ref:
            dogrula(oku(ref), oku(cikti))
        if olc and getattr(self.args, "istatistik", False):
            from z4_istatistik import kayitlar
            self.sureler = kayitlar(sonuc.stderr)
        if iz:
            return cikti, [s for s in sonuc.stderr.splitlines() if s.startswith("IZ,")]
        return cikti


def kararlar(girdi, satirlar, esikler):
    """Aynı yıldız kümesini seçen eşikleri tek ölçümde temsil et."""
    nf = [int(r["n_periyot"]) for r in satirlar]
    isler = [int(r["n_kullanilan"]) * n for r, n in zip(satirlar, nf)]
    gruplar = {}
    for e in sorted(set(esikler), key=lambda x: (x != 256, x)):
        maske = tuple(n >= e for n in nf)
        temsilci = gruplar.setdefault(maske, e)
        pay = sum(w for w, sec in zip(isler, maske) if sec) / sum(isler)
        alt = max((n + 1 for n in nf if n < e), default=0)
        ust = min((n for n in nf if n >= e), default=2147483647)
        yield dict(girdi=girdi, esik=e, alt=alt, ust=ust, en_az=min(nf), en_cok=max(nf),
                   yildiz=len(nf), kosul_saglayan=sum(maske),
                   katlama_payi=round(pay, 6), temsilci=temsilci)


def profil(klasor, girdiler):
    """Seri sonuçlardan bütün farklı karar aralıklarını süre ölçmeden çıkar."""
    araliklar, yildizlar = [], []
    for g in girdiler:
        satirlar = oku(klasor / (g + "_seri.csv"))
        if not satirlar:
            raise ValueError(f"{g}: referans boş")
        sinirlar = {0}
        for r in satirlar:
            nf, n = int(r["n_periyot"]), int(r["n_kullanilan"])
            sinirlar.add(nf + 1)
            yildizlar.append(dict(girdi=g, tic=r["tic"], nf=nf, nokta=n, katlama=n * nf))
        araliklar.extend(sorted(kararlar(g, satirlar, sinirlar), key=lambda s: s["alt"]))
    kaydet(klasor / "araliklar.csv", araliklar)
    kaydet(klasor / "yildizlar.csv", yildizlar)


def tarama(deney):
    args = deney.args
    ozet, sureler = [], []
    for g in args.girdi:
        veri = KOD / (g + ".lcb")
        print(g, "seri referans oluşturuluyor", flush=True)
        ref = deney.kos(veri, g + "_seri")
        if args.profil:
            continue
        gruplar = list(kararlar(g, oku(ref), args.esik))
        ozet.extend(gruplar)
        kaydet(deney.dizin / "kararlar.csv", ozet)
        for e in (s["esik"] for s in gruplar if s["esik"] == s["temsilci"]):
            ad = f"{g}_ic_{e}"
            print(ad, "çalışıyor", flush=True)
            deney.kos(veri, ad, e, ref, args.ekip, args.plan, olc=True)
            r = oku(deney.dizin / "bench.csv")[-1]
            if (r["yontem"] != f"ic_{e}" or r["girdi"] != veri.name or
                    r["dogru"] != "1" or not 0 < float(r["sure_s"]) < math.inf):
                raise ValueError(f"Geçersiz ölçüm {r}")
            dis, ic = args.ekip
            sureler.append(dict(girdi=g, esik=e, dis=dis, ic=ic, sinir=dis*ic,
                                plan=args.plan, medyan_s=r["sure_s"], dogru=1))
            kaydet(deney.dizin / "sureler.csv", sureler)
            print(ad, r["sure_s"], "s, seriyle uyumlu", flush=True)
    profil(deney.dizin, args.girdi)


def main():
    p = argparse.ArgumentParser(description=__doc__, epilog="Seçenek verilmezse sınır ve doğruluk testleri çalışır.")
    kaynak = p.add_mutually_exclusive_group()
    kaynak.add_argument("--dal", default="origin/sena", help="Git dalı veya sürümü (varsayılan origin/sena)")
    kaynak.add_argument("--kaynak", type=Path, help="Git yerine yerel iç içe Z4 kaynağı")
    p.add_argument("--cc", default="gcc", help="OpenMP destekli C derleyicisi")
    mod = p.add_mutually_exclusive_group()
    mod.add_argument("--z3", action="store_true", help="Yalnızca iç içe Z3 indirgeme kontrolleri")
    mod.add_argument("--tara", action="store_true", help="G verilerinde ayrı eşik deneyi")
    mod.add_argument("--profil", action="store_true", help="Sadece seri verilerle karar aralıkları")
    p.add_argument("--esik", type=int, nargs="+", help="Taramada sınanacak IC_ESIK değerleri")
    p.add_argument("--girdi", choices=GIRDI, nargs="+", help="Profil ve tarama girdileri")
    p.add_argument("--ekip", type=int, nargs=2, metavar=("DIS", "IC"),
                   help="Taramada dış ve iç ekip boyutları (varsayılan 2 2)")
    p.add_argument("--plan", choices=("static", "dynamic,1", "dynamic,8", "guided,8"),
                   help="Taramada iç döngü dağıtımı (varsayılan static)")
    args = p.parse_args()
    if not args.tara and (args.esik or args.ekip or args.plan):
        p.error("--esik, --ekip ve --plan yalnızca --tara ile kullanılır")
    if args.girdi and not (args.profil or args.tara):
        p.error("--girdi için --profil veya --tara seçin")
    args.girdi = list(dict.fromkeys(args.girdi or GIRDI))
    args.ekip = args.ekip or (2, 2)
    args.esik = args.esik or ESIKLER
    args.plan = args.plan or "static"
    if min(args.ekip) < 1 or not all(0 <= e <= 2147483647 for e in args.esik):
        p.error("Ekip boyutları pozitif, eşikler negatif olmayan int olmalı")
    deney = Deney(args)
    if args.profil or args.tara:
        calistir(["make", "-C", "kod", *(g + ".lcb" for g in args.girdi)])
        tarama(deney)
    else:
        from z4_ic_tani import tani, z3_tani
        z3_tani(deney, oku, kaydet)
        if not args.z3:
            tani(deney, oku, kaydet, dogrula)


if __name__ == "__main__":
    main()
