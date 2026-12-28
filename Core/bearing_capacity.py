"""Transparent preliminary bearing-capacity framework.

IMPORTANT: Factors below are provisional engineering formulations. Verify against
the project-adopted licensed edition of IS 6403 before design use.
"""
import math

def bearing_factors(phi_deg: float):
    phi = math.radians(max(0.0, min(float(phi_deg), 45.0)))
    if abs(phi) < 1e-10:
        return {"Nc": 5.14, "Nq": 1.0, "Ngamma": 0.0}
    nq = math.exp(math.pi * math.tan(phi)) * math.tan(math.radians(45) + phi / 2) ** 2
    nc = (nq - 1.0) / math.tan(phi)
    # Provisional N_gamma expression; confirm exact code expression.
    ng = 2.0 * (nq + 1.0) * math.tan(phi)
    return {"Nc": nc, "Nq": nq, "Ngamma": ng}

def calculate_bearing_capacity(
    B, L, Df, c, phi, gamma, gamma_sat, water_table_depth,
    q_applied=0.0, fos=3.0, load_angle_deg=0.0, eB=0.0, eL=0.0,
    shape="Rectangular", use_water_table=True
):
    vals = [B, L, Df, c, phi, gamma, gamma_sat, fos]
    if any(v is None for v in vals) or B <= 0 or L <= 0 or Df < 0 or fos <= 0:
        raise ValueError("Check footing dimensions, soil properties and factor of safety.")
    if abs(eB) >= B/2 or abs(eL) >= L/2:
        raise ValueError("Eccentricity places the resultant outside the middle half; no compression-only effective footing area.")
    Be = B - 2*abs(eB)
    Le = L - 2*abs(eL)
    if Be <= 0 or Le <= 0:
        raise ValueError("Effective footing dimensions must be positive.")
    ratio = min(Be, Le) / max(Be, Le)
    if shape == "Strip":
        ratio = 0.0
    elif shape == "Square":
        ratio = 1.0
    elif shape == "Circular":
        # Circular footing represented by equivalent diameter for this preliminary framework.
        Be = Le = min(B, L)
        ratio = 1.0

    factors = bearing_factors(phi)
    Nc, Nq, Ng = factors["Nc"], factors["Nq"], factors["Ngamma"]
    # Effective surcharge at foundation base, accounting for WT above the base.
    q = gamma * Df
    if use_water_table and water_table_depth is not None and water_table_depth < Df:
        gamma_sub = max(0.0, gamma_sat - 9.81)
        q = gamma * max(0.0, water_table_depth) + gamma_sub * (Df - max(0.0, water_table_depth))
    # Provisional shape/depth factors, exposed for engineering verification.
    sc = 1.0 + 0.2 * ratio
    sq = 1.0 + 0.1 * ratio
    sg = 1.0 - 0.4 * ratio
    dc = 1.0 + 0.2 * min(Df / Be, 5.0)
    dq = 1.0 + 0.1 * min(Df / Be, 5.0)
    dg = 1.0

    beta = abs(float(load_angle_deg))
    if beta >= 90:
        raise ValueError("Load inclination must be less than 90 degrees.")
    # Provisional inclination reduction; confirm exact IS 6403 procedure.
    inc = (1.0 - beta / 90.0) ** 2

    gamma_eff = gamma
    wt_corr = 1.0
    if use_water_table and water_table_depth is not None:
        z = float(water_table_depth)
        if z <= Df:
            gamma_eff = max(0.0, gamma_sat - 9.81)
            wt_corr = gamma_eff / gamma if gamma > 0 else 1.0
        elif z < Df + Be:
            gamma_sub = max(0.0, gamma_sat - 9.81)
            wt_corr = (z - Df) / Be + (1 - (z - Df) / Be) * (gamma_sub / gamma if gamma > 0 else 1.0)
            gamma_eff = gamma * wt_corr

    cohesion_term = c * Nc * sc * dc * inc
    surcharge_term = q * (Nq - 1.0) * sq * dq * inc
    unit_weight_term = 0.5 * gamma_eff * Be * Ng * sg * dg * inc
    qnu = cohesion_term + surcharge_term + unit_weight_term
    qns = qnu / fos
    qgs = qns + q
    qgu = qnu + q
    area_eff = Be * Le
    applied_pressure = q_applied / area_eff if q_applied else 0.0

    return {
        "B_eff": Be, "L_eff": Le, "effective_area": area_eff,
        "Nc": Nc, "Nq": Nq, "Ngamma": Ng,
        "sc": sc, "sq": sq, "sgamma": sg,
        "dc": dc, "dq": dq, "dgamma": dg,
        "inclination_factor": inc, "water_table_factor": wt_corr,
        "gamma_effective": gamma_eff, "surcharge_q": q,
        "cohesion_term": cohesion_term, "surcharge_term": surcharge_term,
        "unit_weight_term": unit_weight_term,
        "net_ultimate": qnu, "net_safe": qns,
        "gross_ultimate": qgu, "gross_safe": qgs,
        "applied_pressure": applied_pressure,
        "bearing_utilization": applied_pressure / qgs if qgs > 0 else None,
        "factor_of_safety": fos,
        "method_note": "Preliminary IS 6403-style framework; factors require code-edition verification."
    }
