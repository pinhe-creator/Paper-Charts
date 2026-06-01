"""Chart registry. Add a new chart = add a module here with
META / SCHEMA / DEFAULTS / build_code(params)."""

from . import (line, grouped_bar, scatter_reg, box_violin, heatmap, forest,
               histogram, ecdf, stacked_bar, hbar, qqplot, confusion,
               candlestick, timeseries_shaded, event_study, lorenz,
               vector_field, contour, polar, phase_portrait,
               bode, nyquist, stress_strain, control_chart,
               spectra, titration, arrhenius, energy_levels,
               kaplan_meier, dose_response, volcano, roc,
               pr_curve, calibration, hexbin, persistence_diagram, barcode)

REGISTRY = {
    m.META["id"]: m
    for m in (line, grouped_bar, scatter_reg, box_violin, heatmap, forest,
              histogram, ecdf, stacked_bar, hbar, qqplot, confusion,
              candlestick, timeseries_shaded, event_study, lorenz,
              vector_field, contour, polar, phase_portrait,
              bode, nyquist, stress_strain, control_chart,
              spectra, titration, arrhenius, energy_levels,
              kaplan_meier, dose_response, volcano, roc,
              pr_curve, calibration, hexbin, persistence_diagram, barcode)
}

# Display order in the gallery (grouped loosely by purpose).
ORDER = [
    "line", "scatter_reg",
    "grouped_bar", "stacked_bar", "hbar",
    "box_violin", "histogram", "ecdf", "qqplot", "hexbin",
    "heatmap", "confusion",
    "pr_curve", "calibration",
    "forest",
    "candlestick", "timeseries_shaded", "event_study", "lorenz",
    "vector_field", "contour", "polar", "phase_portrait",
    "bode", "nyquist", "stress_strain", "control_chart",
    "spectra", "titration", "arrhenius", "energy_levels",
    "kaplan_meier", "dose_response", "volcano", "roc",
    "persistence_diagram", "barcode",
]
