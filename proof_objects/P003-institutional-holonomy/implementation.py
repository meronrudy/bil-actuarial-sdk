from bil_actuarial.holonomy import compute_epi_ihs


def institutional_holonomy(bundle: dict) -> dict:
    return compute_epi_ihs(bundle["invariants"])
