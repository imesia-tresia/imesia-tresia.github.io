"""OutputConfig に従って、描画あり/なしでシミュレーションを回し、保存する。"""
import dataclasses
import time
from datetime import datetime

from simulation.analysis.order import classify, domain_fractions, format_domains, format_order
from simulation.conditions import write_conditions
from simulation.visualization.output import FrameRecorder, wants_recording


def run(sim, output):
    started = datetime.now()
    if output.add_timestamp:
        output = dataclasses.replace(output, name=f"{output.name}_{started:%Y%m%d-%H%M%S}")
    if output.save_conditions:
        write_conditions(sim, output, started)

    recorder = None
    if wants_recording(output):
        recorder = FrameRecorder(output)
        recorder.record_initial(sim)

    def on_step(s):
        if recorder is not None:
            recorder.maybe_record(s)

    start = time.perf_counter()

    if output.show:
        from simulation.visualization.animation import run_live, show_snapshot

        if output.show_initial:
            show_snapshot(sim, output)
        print("animation started")
        run_live(sim, output, on_step=on_step)
        print("animation finished")
    else:
        def headless_step(s):
            on_step(s)
            if output.progress_every and s.step_count % output.progress_every == 0:
                c = s.state.counts()
                n_crystal = c["crystal_A"] + c["crystal_B"]
                print(f"step {s.step_count:>6}  crystal={n_crystal:>5}  "
                      f"{format_order(classify(s.state.crystal))}")

        sim.run(output.steps, callback=headless_step)

    elapsed = time.perf_counter() - start
    counts = sim.state.counts()
    order = format_order(classify(sim.state.crystal))
    print(f"{sim.step_count} steps, {elapsed:.1f} s, final: {counts}")
    print("order:", order)
    domains = None
    if output.domain_window:
        domains = format_domains(*domain_fractions(sim.state.crystal, output.domain_window),
                                 window=output.domain_window)
        print(domains)

    saved = []
    if recorder is not None:
        recorder.record_final(sim)
        saved = recorder.save()

    if output.save_conditions:
        result = {
            "steps": sim.step_count,
            "経過時間": f"{elapsed:.1f} s",
            "最終状態": counts,
            "order": order,
        }
        if domains:
            result["局所判定"] = domains
        if sim.action_logs:
            result["作用ログ(補助的な記録)"] = sim.action_logs
        result["保存したファイル"] = [p.name for p in saved] or "なし"
        saved.append(write_conditions(sim, output, started, result))

    for path in saved:
        print("saved:", path)

    return sim
