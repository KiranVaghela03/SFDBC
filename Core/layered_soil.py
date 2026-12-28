def validate_layers(layers):
    if not layers:
        raise ValueError("At least one soil layer is required.")
    for layer in layers:
        if layer["thickness_m"] <= 0 or layer["modulus_kpa"] <= 0:
            raise ValueError("Layer thickness and modulus must be positive.")
    return True
