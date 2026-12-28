def effective_dimensions(B, L, Mx=0.0, My=0.0, V=0.0):
    if B <= 0 or L <= 0 or V <= 0:
        raise ValueError("B, L and vertical load must be positive.")
    # Convention: Mx causes eccentricity across B; My across L.
    eB = abs(Mx / V)
    eL = abs(My / V)
    return {"eB": eB, "eL": eL, "B_eff": B-2*eB, "L_eff": L-2*eL}
