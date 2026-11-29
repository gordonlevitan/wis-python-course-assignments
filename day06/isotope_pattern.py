"""Isotope pattern of a molecule, as seen in a mass spectrum.

Most elements have more than one stable isotope. Carbon is 98.93% 12C and
1.07% 13C, chlorine is about 3:1 35Cl:37Cl, and bromine is almost 1:1
79Br:81Br. A molecule is therefore not one mass but a small family of
peaks: M, M+1, M+2, ... Their heights are a fingerprint that chemists use
to see, for example, how many Cl or Br atoms a compound has.

This module calculates that pattern from the molecular formula. The
formula parsing comes from ``organic_formula.py``; isotope masses and
natural abundances are read from ``isotopes.csv``.

How it works: the pattern of one atom is its list of isotopes. The pattern
of two atoms is every combination of the two, grouped by nominal mass
(a "convolution"). Adding the atoms of the formula one by one gives the
pattern of the whole molecule.

Usage:
    python3 isotope_pattern.py C6H5Br C6H4Cl2
"""

import csv
import os
import sys
from collections import defaultdict

import organic_formula

ISOTOPES_FILE = os.path.join(organic_formula.HERE, "isotopes.csv")

# peaks smaller than this fraction of the total are dropped during the calculation
PRUNE = 1e-12


def load_isotopes(path=ISOTOPES_FILE):
    """Read isotope data into a dict: symbol -> list of (mass_number, mass, abundance)."""
    isotopes = defaultdict(list)
    with open(path, newline="") as fh:
        for row in csv.DictReader(fh):
            isotopes[row["symbol"]].append(
                (int(row["mass_number"]), float(row["mass"]), float(row["abundance"])))
    return dict(isotopes)


ISOTOPES = load_isotopes()


def _combine(pattern_a, pattern_b):
    """Convolve two patterns.

    A pattern is a dict: nominal mass -> [probability, probability * exact mass].
    Keeping probability * mass lets us report the average exact mass of each
    peak, because a peak like M+1 is really a mix of 13C, 15N, 2H, ...
    """
    result = defaultdict(lambda: [0.0, 0.0])
    for nominal_a, (p_a, pm_a) in pattern_a.items():
        for nominal_b, (p_b, pm_b) in pattern_b.items():
            p = p_a * p_b
            if p < PRUNE:
                continue
            peak = result[nominal_a + nominal_b]
            peak[0] += p
            # mass of the combination = mass_a + mass_b, weighted by p
            peak[1] += pm_a * p_b + pm_b * p_a
    return dict(result)


def isotope_pattern(formula, min_percent=0.01):
    """Return the isotope peaks of a formula, tallest peak scaled to 100.

    Each peak is a dict with ``nominal`` (integer mass), ``mass`` (average
    exact mass of the peak), ``probability`` (fraction of all molecules) and
    ``relative`` (height in % of the tallest peak). Peaks below
    ``min_percent`` of the tallest one are left out.
    """
    atoms = organic_formula.parse_formula(formula)
    pattern = {0: [1.0, 0.0]}
    for element, count in atoms.items():
        if element not in ISOTOPES:
            raise ValueError("No isotope data for element {!r}".format(element))
        single = {mn: [ab, ab * mass] for mn, mass, ab in ISOTOPES[element]}
        for _ in range(count):
            pattern = _combine(pattern, single)

    tallest = max(p for p, _ in pattern.values())
    peaks = []
    for nominal in sorted(pattern):
        p, pm = pattern[nominal]
        relative = 100 * p / tallest
        if relative >= min_percent:
            peaks.append({
                "nominal": nominal,
                "mass": round(pm / p, 4),
                "probability": p,
                "relative": round(relative, 2),
            })
    return peaks


def label_peaks(peaks, formula):
    """Name each peak relative to the monoisotopic peak: M, M+1, M+2, ...

    Usually the monoisotopic peak is the lightest one, but for boron
    (10B is lighter than the more common 11B) there can be M-1, M-2 peaks.
    """
    mono = round(organic_formula.monoisotopic_mass(organic_formula.parse_formula(formula)))
    labels = []
    for peak in peaks:
        shift = peak["nominal"] - mono
        labels.append("M" if shift == 0 else "M{:+d}".format(shift))
    return labels


def halogen_hint(formula):
    """A short explanation of the pattern for Cl and Br, the classic textbook cases."""
    atoms = organic_formula.parse_formula(formula)
    cl, br = atoms.get("Cl", 0), atoms.get("Br", 0)
    if not cl and not br:
        return None
    parts = []
    if cl:
        parts.append("{} Cl (35Cl:37Cl is about 3:1)".format(cl))
    if br:
        parts.append("{} Br (79Br:81Br is about 1:1)".format(br))
    last = 2 * (cl + br)
    peaks = ", ".join("M+{}".format(n) for n in range(2, last + 1, 2))
    template = "a strong {} peak" if last == 2 else "strong {} peaks"
    return ("Contains {}, so expect " + template + ".").format(" and ".join(parts), peaks)


def print_pattern(formula):
    peaks = isotope_pattern(formula)
    labels = label_peaks(peaks, formula)
    print("Isotope pattern of {}".format(organic_formula.hill_formula(
        organic_formula.parse_formula(formula))))
    print("{:<6} {:>6} {:>12} {:>8}  ".format("peak", "m/z", "exact mass", "rel. %"))
    for label, peak in zip(labels, peaks):
        if peak["relative"] < 0.1:
            continue
        bar = "#" * round(peak["relative"] / 2.5)
        print("{:<6} {:>6} {:>12.4f} {:>8.2f}  {}".format(
            label, peak["nominal"], peak["mass"], peak["relative"], bar))
    hint = halogen_hint(formula)
    if hint:
        print(hint)
    print()


def main(argv):
    if not argv:
        print("Usage: python3 isotope_pattern.py FORMULA [FORMULA ...]")
        return 1
    for formula in argv:
        try:
            print_pattern(formula)
        except ValueError as exc:
            print("Error: {}\n".format(exc))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
