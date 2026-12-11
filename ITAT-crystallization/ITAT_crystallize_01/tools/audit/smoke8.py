import sys
sys.path[:0] = ['.', 'experiments/candidates']   # ルートで実行
import h8_t1 as m
from dataclasses import replace
m.BASE_OUTPUT = replace(m.BASE_OUTPUT, steps=300)
print(len(m.CASES))
cs = [{**m.E0[1], 'seed': 1}, {**m.E1[2], 'seed': 1}, {**m.E1[6], 'seed': 1}, {**m.E1N[3], 'seed': 1}]
rows = [m.one_run(c) for c in cs]
for r in rows:
    print({k: r[k] for k in ['condition', 'crystal', 'dp', 'clip%', 'det_try', 'det_n', 'det_q0', 'det_q',
                             'p0_plus', 'p_plus', 'p0_minus', 'p_minus', 'det_plus', 'det_minus']})
m.summarize(rows)
print(rows[1]['det_hist'])
