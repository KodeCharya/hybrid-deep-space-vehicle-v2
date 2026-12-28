"""Shared constants and helpers for V2 physics scripts."""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG_DIR = os.path.join(ROOT, "Configuration")
RESULTS_DIR = os.path.join(ROOT, "Physics", "results")
PLOTS_DIR = os.path.join(ROOT, "Engineering_Analysis", "plots")

# Physical constants (SI, CODATA / IAU nominal values)
SIGMA = 5.670374419e-8      # Stefan-Boltzmann constant [W/m2/K4]
G0 = 9.80665                # standard gravity [m/s2]
AU_M = 1.495978707e11       # astronomical unit [m]
MU_SUN = 1.32712440018e20   # heliocentric gravitational parameter [m3/s2]
SOLAR_CONSTANT = 1361.0     # solar irradiance at 1 AU [W/m2]

os.makedirs(RESULTS_DIR, exist_ok=True)
os.makedirs(PLOTS_DIR, exist_ok=True)


def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def master():
    return load_json(os.path.join(CFG_DIR, "master_parameters.json"))


def v1cfg():
    return load_json(os.path.join(CFG_DIR, "spacecraft_parameters.json"))


def save_result(name, data):
    path = os.path.join(RESULTS_DIR, name + ".json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    print("WROTE", path)
    return path


def save_plot(fig, name):
    path = os.path.join(PLOTS_DIR, name + ".png")
    fig.savefig(path, dpi=140, bbox_inches="tight")
    print("PLOT ", path)
    return path


def mpl():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({
        "figure.facecolor": "#0b1220",
        "axes.facecolor": "#101a2c",
        "savefig.facecolor": "#0b1220",
        "axes.edgecolor": "#7f93ad",
        "axes.labelcolor": "#e6edf5",
        "text.color": "#e6edf5",
        "xtick.color": "#c2cede",
        "ytick.color": "#c2cede",
        "grid.color": "#2a3a52",
        "axes.titlecolor": "#ffffff",
        "font.size": 10,
    })
    return plt
