"""たくさんの計算(1 回 = 1 つの条件 × 1 つの seed)をまとめて実行する(ver1.3.05.5)。

    rows, info = run_cases(one_run, cases, workers=16)

    workers = 1 : 1 回ずつ順に実行する(このプロセスの中で)
    workers ≥ 2 : その数のプロセスで並列に実行する(multiprocessing.Pool、1 回ずつ配る)

1 回の計算は 1 つのプロセスの中で独立に行い、乱数は各回の中で seed から作る(レシピの one_run の責任)。
そのため結果は seed だけで決まり、並列数や終わる順番によらない。

- 失敗した回: 例外を受け止めて記録し、ほかの回は最後まで続ける。rows の該当する場所は None。
- rows: cases と同じ順番(終わった順ではない)。
- info: 並列数、時間、失敗した回、メモリ(このプロセスと子プロセスの RSS の合計の最大値)、CPU 使用率。
  メモリと CPU は psutil で一定間隔ごとに測る(psutil がなければ測らない)。
"""
import os
import sys
import threading
import time
import traceback
from datetime import datetime
from multiprocessing import Pool

try:
    import psutil
except ImportError:          # pragma: no cover
    psutil = None


def cli_workers(default, argv=None):
    """コマンドラインの --workers N(または --workers=N)を読む。なければ default。"""
    argv = sys.argv[1:] if argv is None else argv
    for i, arg in enumerate(argv):
        if arg == "--workers" and i + 1 < len(argv):
            return _check_workers(int(argv[i + 1]))
        if arg.startswith("--workers="):
            return _check_workers(int(arg.split("=", 1)[1]))
    return _check_workers(default)


def _check_workers(n):
    if n < 1:
        raise ValueError(f"workers は 1 以上: {n}")
    return n


def _guarded(item):
    index, func, case = item
    start = time.perf_counter()
    try:
        row, error = func(case), None
    except Exception:            # 1 回の失敗で全体を止めない
        row, error = None, traceback.format_exc()
    return index, row, error, time.perf_counter() - start, os.getpid()


class _Monitor:
    """このプロセスと子プロセスのメモリ(RSS の合計)と、PC 全体の CPU 使用率を一定間隔で測る。"""

    def __init__(self, interval=1.0):
        self.interval = interval
        self.peak_rss = 0
        self.peak_system_used = 0
        self.cpu = []
        self._stop = threading.Event()
        self._thread = None

    def _sample(self):
        me = psutil.Process()
        rss = 0
        for p in [me] + me.children(recursive=True):
            try:
                rss += p.memory_info().rss
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
        self.peak_rss = max(self.peak_rss, rss)
        self.peak_system_used = max(self.peak_system_used, psutil.virtual_memory().used)
        self.cpu.append(psutil.cpu_percent(interval=None))

    def _loop(self):
        while not self._stop.wait(self.interval):
            self._sample()

    def __enter__(self):
        if psutil is not None:
            psutil.cpu_percent(interval=None)        # 1 回目は基準合わせ
            self._sample()
            self._thread = threading.Thread(target=self._loop, daemon=True)
            self._thread.start()
        return self

    def __exit__(self, *exc):
        if self._thread is not None:
            self._stop.set()
            self._thread.join()
            self._sample()

    def result(self):
        if psutil is None:
            return {}
        gb = 1024 ** 3
        return {
            "peak_rss_gb": round(self.peak_rss / gb, 2),
            "peak_system_used_gb": round(self.peak_system_used / gb, 2),
            "system_total_gb": round(psutil.virtual_memory().total / gb, 1),
            "mean_cpu%": round(sum(self.cpu[1:]) / len(self.cpu[1:]), 1) if len(self.cpu) > 1 else "",
        }


def run_cases(one_run, cases, workers=1, progress=True, monitor_interval=1.0):
    """cases の各要素に one_run を適用する。戻り値 (rows, info)。

    one_run はモジュールの一番外側で定義した関数にする(並列のとき子プロセスへ送るため)。
    """
    workers = _check_workers(workers)
    items = [(i, one_run, case) for i, case in enumerate(cases)]
    rows = [None] * len(cases)
    errors, seconds, pids = {}, [None] * len(cases), set()
    started = datetime.now()
    start = time.perf_counter()
    done = 0

    def collect(result):
        nonlocal done
        index, row, error, sec, pid = result
        rows[index], seconds[index] = row, sec
        pids.add(pid)
        if error is not None:
            errors[index] = error
        done += 1
        if progress:
            mark = "  失敗" if error is not None else ""
            print(f"\r[{done}/{len(cases)}] {time.perf_counter() - start:.0f} s{mark}   ",
                  end="" if error is None else "\n", flush=True)

    with _Monitor(monitor_interval) as mon:
        if workers == 1:
            for item in items:
                collect(_guarded(item))
        else:
            with Pool(min(workers, max(1, len(items)))) as pool:
                for result in pool.imap_unordered(_guarded, items, chunksize=1):
                    collect(result)
    if progress:
        print()
    total = time.perf_counter() - start
    ok = [s for i, s in enumerate(seconds) if s is not None and i not in errors]
    info = {
        "started": started.strftime("%Y-%m-%d %H:%M:%S"),
        "mode": "serial" if workers == 1 else "parallel",
        "workers": workers,
        "cpu_count": os.cpu_count(),
        "cases": len(cases),
        "ok": len(cases) - len(errors),
        "failed": len(errors),
        "total_s": round(total, 1),
        "runs_per_min": round(60 * len(cases) / total, 2) if total > 0 else "",
        "run_s_mean": round(sum(ok) / len(ok), 1) if ok else "",
        "run_s_min": round(min(ok), 1) if ok else "",
        "run_s_max": round(max(ok), 1) if ok else "",
        "processes_used": len(pids),
        **mon.result(),
        "failures": [{"index": i, "case": cases[i], "error": errors[i]} for i in sorted(errors)],
    }
    return rows, info


def write_run_info(path, info, title=""):
    """info をテキストで保存する(失敗した回はエラーの全文も)。"""
    lines = [f"# 実行情報 {title}".rstrip()]
    for key, value in info.items():
        if key != "failures":
            lines.append(f"{key}: {value}")
    for f in info["failures"]:
        lines += ["", f"## 失敗 index={f['index']} case={f['case']}", f["error"].rstrip()]
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")


def format_run_info(info):
    keys = ("mode", "workers", "cases", "ok", "failed", "total_s", "runs_per_min", "run_s_mean",
            "peak_rss_gb", "mean_cpu%")
    text = "  ".join(f"{k}={info[k]}" for k in keys if k in info)
    for f in info["failures"]:
        text += f"\n  失敗: index={f['index']} case={f['case']}: {f['error'].strip().splitlines()[-1]}"
    return text


def run_and_save(one_run, cases, out_dir, workers, title=""):
    """run_cases で実行し、成功した回を out_dir/summary.csv、実行情報を out_dir/run_info.txt に保存する。

    戻り値 (成功した回の rows, info)。rows は cases の順番。
    """
    import csv
    from pathlib import Path

    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    rows, info = run_cases(one_run, cases, workers)
    ok = [r for r in rows if r is not None]
    if ok:
        with open(out_dir / "summary.csv", "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=list(ok[0]))
            writer.writeheader()
            writer.writerows(ok)
    write_run_info(out_dir / "run_info.txt", info, title)
    print(format_run_info(info))
    return ok, info
