def effective_unit_weight(gamma_sat, gamma_water=9.81):
    return max(0.0, gamma_sat - gamma_water)
