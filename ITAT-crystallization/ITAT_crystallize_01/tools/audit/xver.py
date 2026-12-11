import sys, hashlib
from dataclasses import replace
root = sys.argv[1]
sys.path[:0] = [root, root + "/tests"]
from golden_cases import cases
from simulation.main import initialize
from simulation.candidates.attach import RelationAttach, ContactAttach
from simulation.candidates.field import FieldAttach, random_field
from simulation.candidates.direction import RelationGuide, RelationObserver
init, make_physics = cases()["t1_metropolis"]
sets = {
 "Cs": lambda: [RelationAttach(2.0, "suppress", target="dstripe2"), RelationObserver(target="dstripe2")],
 "Cx": lambda: [RelationAttach(2.0, "scale", target="dstripe2")],
 "Bs": lambda: [ContactAttach(2.0)],
 "Lx": lambda: [FieldAttach(2.0, "scale", target="hstripe2")],
 "Ns": lambda: [FieldAttach(1.0, "suppress", field=random_field((init.size, init.size)))],
 "H2C": lambda: [RelationGuide(2.0, target="dstripe2")],
}
for k, f in sets.items():
    sim = initialize(replace(init, rng_seed=7), make_physics(actions=f()), verbose=False)
    sim.run(400)
    s = sim.state
    print(k, hashlib.sha1(s.crystal.tobytes() + s.grid.tobytes() + s.particle_state.tobytes()).hexdigest()[:12])
