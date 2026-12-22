"""Zero-dimensional ignition estimate for a D-T stellarator. An order-of-magnitude tool, not a design code."""
import numpy as np

ELEMENTARY_CHARGE = 1.602e-19
MU0 = 4e-7 * np.pi
FUEL_FRACTION = 0.82  # deuterium and tritium ions per electron
ION_FRACTION = 0.9  # all ions per electron
ALPHA_LOSS = 0.05
Z_EFFECTIVE = 1.5


def dt_reactivity(temperature):
    """D-T reactivity in m^3/s for a temperature in keV (Bosch and Hale, 1992)."""
    t = temperature
    gamow, mass = 34.3827, 1124656
    c1, c2, c3, c4, c5, c6, c7 = 1.17302e-9, 1.51361e-2, 7.51886e-2, 4.60643e-3, 1.35e-2, -1.0675e-4, 1.366e-5
    theta = t / (1 - t * (c2 + t * (c4 + t * c6)) / (1 + t * (c3 + t * (c5 + t * c7))))
    xi = (gamow**2 / (4 * theta)) ** (1 / 3)
    return 1e-6 * c1 * theta * np.sqrt(xi / (mass * t**3)) * np.exp(-3 * xi)


def operating_point(major_radius, minor_radius, field, temperature, density, iota=0.42):
    """Self-heated steady state for a central temperature (keV) and central density (1e20 / m^3).

    Returns None if radiation exceeds alpha heating. `h_factor` is the confinement needed relative to the ISS04
    scaling, `sudo_ratio` is the mean density relative to the Sudo limit.
    """
    rho = np.linspace(0, 0.999, 400)
    weights = rho / rho.sum()
    volume = 2 * np.pi**2 * major_radius * minor_radius**2
    n = density * 1e20 * (1 - rho**2) ** 0.35
    t = temperature * (1 - rho**2) ** 1.2 + 0.05
    joule = t * 1e3 * ELEMENTARY_CHARGE

    fusion_density = (FUEL_FRACTION * n / 2) ** 2 * dt_reactivity(t) * 17.6e6 * ELEMENTARY_CHARGE
    fusion = (weights * fusion_density).sum() * volume
    alpha = fusion / 5 * (1 - ALPHA_LOSS)
    radiation = (weights * 5.35e-37 * Z_EFFECTIVE * n**2 * np.sqrt(t)).sum() * volume
    heating = alpha - radiation
    if heating <= 0:
        return None

    stored = (weights * 1.5 * (1 + ION_FRACTION) * n * joule).sum() * volume
    pressure = (weights * (1 + ION_FRACTION) * n * joule).sum()
    line_density = n.mean() / 1e19
    iss04 = (0.134 * minor_radius**2.28 * major_radius**0.64 * (heating / 1e6) ** -0.61
             * line_density**0.54 * field**0.84 * iota**0.41)
    sudo = 2.5 * np.sqrt(alpha / 1e6 * field / (minor_radius**2 * major_radius))  # 1e19 / m^3
    return {"fusion_mw": fusion / 1e6, "h_factor": stored / heating / iss04,
            "beta": pressure / (field**2 / (2 * MU0)), "sudo_ratio": line_density / sudo}
