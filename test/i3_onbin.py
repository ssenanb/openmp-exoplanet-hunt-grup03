"""İ3 deneyi. Aynı Task sürümünde 10 dakikalık binlemenin etkisini ölçer."""
import argparse
import contextlib
import math
import os
import sys
import tempfile
from pathlib import Path

from z4_ic_esik import KOD, KOK, calistir, kaydet, oku

sys.path.insert(0, str(KOD))
import degerlendir


def tablo(aday, gercek, p, sure):
    satirlar = oku(aday)
    adaylar = {r["tic"]: r for r in satirlar}
    if len(adaylar) != len(satirlar) or set(adaylar) != {r["tic"] for r in gercek}:
        raise ValueError("Eksik veya yinelenen TIC")
    say = {k: [0, 0] for k in ("sn5_10", "sn10_15", "sn15_25", "tumu", "yanlis_alarm")}
    for r in gercek:
        a = adaylar[r["tic"]]
        sde, periyot = float(a["sde"]), float(a["periyot_g"])
        if not math.isfinite(sde) or not 0 < periyot < math.inf or int(a["n"]) != int(r["n"]):
            raise ValueError(f"Geçersiz aday veya veri eşleşmesi {r['tic']}")
        if r["senaryo"] == "sinyalsiz":
            gruplar, bulundu = ["yanlis_alarm"], sde >= 7
        elif r["senaryo"] in ("gezegen", "aktif_gezegen"):
            sn = float(r["snr_hedef"])
            gruplar = ["sn5_10" if sn < 10 else "sn10_15" if sn < 15 else "sn15_25", "tumu"]
            bulundu = sde >= 7 and degerlendir.oran(periyot, float(r["periyot"])) == "esas"
        else:
            continue
        for k in gruplar:
            say[k][0] += int(bulundu)
            say[k][1] += 1
    return dict(surum=aday.stem, p=p, **{k: f"{b}/{n}" for k, (b, n) in say.items()},
                sure_s=sure, nokta=sum(int(a["n_kullanilan"]) for a in satirlar))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--tam", action="store_true", help="240 yıldızlı D paketi")
    ap.add_argument("--p", type=int, default=4)
    args = ap.parse_args()
    mevcut = len(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else os.cpu_count()
    if args.p < 1 or (mevcut and args.p > mevcut):
        ap.error("İş parçacığı sayısı sistemin izin verdiği aralıkta olmalı")
    kok = KOK / ".cache/i3"
    kok.mkdir(parents=True, exist_ok=True)
    dizin = Path(tempfile.mkdtemp(dir=kok, prefix="D-" if args.tam else "mini-"))
    print("İ3 çıktı dizini", dizin, flush=True)
    n = 240 if args.tam else 4
    veri = dizin / ("D-dogrulama.lcb" if args.tam else "mini.lcb")
    gercek = dizin / "gercek.csv"
    calistir([sys.executable, KOD / "sentetik_uret.py", "--yildiz", str(n), "--tohum", "2026",
              "-o", veri, "--gercek", gercek])
    etiket = oku(gercek)
    if len({r["tic"] for r in etiket}) != n or len(etiket) != n:
        raise ValueError("Etiket sayısı yanlış")
    sonuclar, oranlar = [], []
    for ad, p in (("seri", 1), ("task", args.p), ("task_onbin10", args.p)):
        print(ad, flush=True)
        cikti = dizin / (ad + ".csv")
        ham = dizin / (ad + "_bench.csv")
        ortam = dict(os.environ, OMP_NUM_THREADS=str(p), OMP_THREAD_LIMIT=str(p),
                     OMP_PLACES="cores", OMP_PROC_BIND="close", OMP_DYNAMIC="FALSE",
                     BENCH_CSV=str(ham))
        program = KOD / ("bls_seri" if ad == "seri" else "bls_paralel_z4_task")
        cmd = [program, "-i", veri, "-o", cikti]
        if not args.tam:
            cmd.extend(["--pmax", "0.8"])
        sure = ""
        if ad != "seri":
            cmd.extend(["--olc", "--ref", dizin / "seri.csv"] if ad == "task"
                       else ["--olc", "--onbin", "10"])
        sonuc = calistir(cmd, env=ortam)
        if ad != "seri":
            kayit, = oku(ham)
            sure = float(kayit["sure_s"])
            if kayit["dogru"] != "1" or int(kayit["p"]) != p or not 0 < sure < math.inf:
                raise ValueError("Geçersiz bench.h kaydı")
        with (dizin / (ad + ".log")).open("w") as log, contextlib.redirect_stdout(log):
            print(sonuc.stderr, sonuc.stdout)
            if ad == "task" and not degerlendir.dogruluk(cikti, dizin / "seri.csv"):
                raise ValueError("Binlemesiz Task seriyle uyuşmuyor")
            oranlar.append(degerlendir.geri_bulma(cikti, gercek, 7))
        sonuclar.append(tablo(cikti, etiket, p, sure))
        kaydet(dizin / "tablo7.csv", sonuclar)
    if oranlar[0] != oranlar[1]:
        raise ValueError("Seri ve Task geri bulma veya yanlış alarm oranları farklı")
    once, sonra = sonuclar[1:]
    if sonra["nokta"] >= once["nokta"]:
        raise ValueError("Binleme nokta sayısını azaltmadı")
    fark = once["sure_s"] - sonra["sure_s"]
    ozet = dict(girdi=veri.name, p=args.p, kazanilan_s=fark,
                sure_azalmasi_yuzde=100*fark/once["sure_s"],
                geri_bulma_farki_puan=100*(oranlar[2][0]-oranlar[1][0]),
                yanlis_alarm_farki_puan=100*(oranlar[2][1]-oranlar[1][1]))
    kaydet(dizin / "fark.csv", [ozet])
    print(f"{n} yıldız kontrol edildi. Süre değişimi {-ozet['sure_azalmasi_yuzde']:+.2f}%, "
          f"geri bulma farkı {ozet['geri_bulma_farki_puan']:+.2f} yüzde puan.")


if __name__ == "__main__":
    main()
