#!/usr/bin/env python3
"""Run all V2 physics and mission calculations in order."""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = [
    "Configuration/build_master_database.py",
    "Physics/reactor_power.py",
    "Physics/thermal_radiator.py",
    "Physics/electric_propulsion.py",
    "Physics/ntp_propulsion.py",
    "Physics/solar_battery.py",
    "Physics/budgets.py",
    "Physics/structural_fe.py",
    "Simulation/mission_simulation.py",
]


def main():
    for s in SCRIPTS:
        path = os.path.join(ROOT, s)
        print("\n=== RUN", s, "===")
        r = subprocess.run([sys.executable, path], cwd=ROOT)
        if r.returncode != 0:
            print("FAILED:", s, "exit", r.returncode)
            sys.exit(r.returncode)
    print("\nALL PHYSICS AND SIMULATION SCRIPTS PASSED")


if __name__ == "__main__":
    main()
