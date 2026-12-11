"""エネルギー → 付着/脱離の確率(metropolis モデル)。戻り値は [0, 1]。"""
import math

from simulation.config import SPECIES_NAME


def _metropolis(delta_g, kT):
    # min(1, exp(-ΔG/kT)) を overflow せずに計算
    return math.exp(min(0.0, -delta_g / kT))


def attach_probability(energy, species, kinetics):
    delta_g = energy - kinetics.delta_mu[SPECIES_NAME[species]]
    return kinetics.nu_attach * _metropolis(delta_g, kinetics.kT)


def detach_probability(energy, species, kinetics):
    delta_g = -energy + kinetics.delta_mu[SPECIES_NAME[species]]
    return kinetics.nu_detach * _metropolis(delta_g, kinetics.kT)
