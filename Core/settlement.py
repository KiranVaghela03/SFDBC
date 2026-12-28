"""Simplified settlement estimators. Inputs and assumptions must be reviewed."""
import math

def immediate_elastic_settlement(q_net_kpa, B_m, E_kpa, poisson, influence_factor=1.0):
    if B_m <= 0 or E_kpa <= 0 or not (0 <= poisson < 0.5):
        raise ValueError("B and E must be positive; Poisson's ratio must be in [0, 0.5).")
    s_m = q_net_kpa * B_m * (1 - poisson**2) / E_kpa * influence_factor
    return {"settlement_mm": max(0.0, s_m * 1000), "method": "Simplified elastic half-space estimate"}

def consolidation_settlement(H_m, Cc, e0, sigma0_kpa, delta_sigma_kpa, Cr=None, recompression=False, preconsolidation_kpa=None):
    if H_m <= 0 or e0 < 0 or sigma0_kpa <= 0 or delta_sigma_kpa < 0:
        raise ValueError("Invalid consolidation inputs.")
    if recompression and Cr is not None and preconsolidation_kpa and sigma0_kpa + delta_sigma_kpa <= preconsolidation_kpa:
        index = Cr
    else:
        index = Cc
    s_m = H_m * index / (1 + e0) * math.log10((sigma0_kpa + delta_sigma_kpa) / sigma0_kpa)
    return {"settlement_mm": max(0.0, s_m * 1000), "method": "1-D consolidation (normally consolidated or selected index)"}

def layered_elastic_settlement(q_kpa, layers):
    """Simplified sublayer sum: s = sum(delta_sigma_i * H_i / E_i)."""
    total_m = 0.0
    details = []
    for i, layer in enumerate(layers, start=1):
        H = float(layer["thickness_m"])
        E = float(layer["modulus_kpa"])
        influence = float(layer.get("stress_influence", 1.0))
        if H <= 0 or E <= 0 or influence < 0:
            raise ValueError("Layer thickness/modulus must be positive and influence non-negative.")
        ds = q_kpa * influence
        sm = ds * H / E
        total_m += sm
        details.append({"layer": i, "delta_sigma_kpa": ds, "settlement_mm": sm*1000})
    return {"settlement_mm": total_m*1000, "layers": details, "method": "Simplified elastic sublayer summation"}
