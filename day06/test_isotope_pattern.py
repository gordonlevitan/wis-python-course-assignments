"""Tests for the isotope pattern feature added in day06."""

import io
import unittest
from contextlib import redirect_stdout

import isotope_pattern
import organic_formula


def relative(formula, label):
    peaks = isotope_pattern.isotope_pattern(formula)
    labels = isotope_pattern.label_peaks(peaks, formula)
    return dict(zip(labels, (p["relative"] for p in peaks))).get(label, 0.0)


class TestIsotopeData(unittest.TestCase):
    def test_every_element_has_isotopes(self):
        self.assertEqual(set(isotope_pattern.ISOTOPES), set(organic_formula.ELEMENTS))

    def test_abundances_add_up_to_one(self):
        for element, isotopes in isotope_pattern.ISOTOPES.items():
            with self.subTest(element=element):
                self.assertAlmostEqual(sum(ab for _, _, ab in isotopes), 1.0, places=4)

    def test_most_abundant_isotope_is_monoisotopic_mass(self):
        for element, isotopes in isotope_pattern.ISOTOPES.items():
            with self.subTest(element=element):
                _, mass, _ = max(isotopes, key=lambda iso: iso[2])
                self.assertAlmostEqual(
                    mass, organic_formula.ELEMENTS[element]["monoisotopic_mass"], places=6)


class TestPattern(unittest.TestCase):
    def test_probabilities_add_up_to_one(self):
        for formula in ["C8H10N4O2", "C6H4Cl2", "CH2Br2", "C60"]:
            with self.subTest(formula=formula):
                peaks = isotope_pattern.isotope_pattern(formula, min_percent=0)
                self.assertAlmostEqual(sum(p["probability"] for p in peaks), 1.0, places=6)

    def test_average_of_pattern_is_molecular_weight(self):
        for formula in ["C8H10N4O2", "C6H5Br", "C9H8O4"]:
            with self.subTest(formula=formula):
                peaks = isotope_pattern.isotope_pattern(formula, min_percent=0)
                average = sum(p["probability"] * p["mass"] for p in peaks)
                mw = organic_formula.molecular_weight(organic_formula.parse_formula(formula))
                self.assertAlmostEqual(average, mw, delta=0.01)

    def test_m_peak_is_monoisotopic_mass(self):
        peaks = isotope_pattern.isotope_pattern("C8H10N4O2")
        self.assertEqual(peaks[0]["mass"], organic_formula.analyze("C8H10N4O2")["monoisotopic_mass"])
        self.assertEqual(peaks[0]["relative"], 100)

    def test_single_atom_is_its_isotopes(self):
        peaks = isotope_pattern.isotope_pattern("Cl", min_percent=0)
        self.assertEqual([p["nominal"] for p in peaks], [35, 37])
        self.assertAlmostEqual(peaks[1]["relative"], 100 * 0.2424 / 0.7576, places=1)

    def test_m_plus_1_grows_with_carbon(self):
        # each carbon adds about 1.1% to M+1
        self.assertAlmostEqual(relative("CH4", "M+1"), 1.1, delta=0.05)
        self.assertAlmostEqual(relative("C10H22", "M+1"), 11.1, delta=0.2)

    def test_one_bromine(self):
        self.assertAlmostEqual(relative("C6H5Br", "M+2"), 97.3, delta=0.5)

    def test_two_chlorines(self):
        self.assertAlmostEqual(relative("C6H4Cl2", "M+2"), 64, delta=1)
        self.assertAlmostEqual(relative("C6H4Cl2", "M+4"), 10.3, delta=0.5)

    def test_two_bromines_middle_peak_is_tallest(self):
        self.assertEqual(relative("CH2Br2", "M+2"), 100)
        self.assertAlmostEqual(relative("CH2Br2", "M"), 51.4, delta=0.5)

    def test_c60_m_plus_1(self):
        self.assertAlmostEqual(relative("C60", "M+1"), 64.9, delta=0.5)

    def test_boron_gives_peaks_below_m(self):
        labels = isotope_pattern.label_peaks(isotope_pattern.isotope_pattern("BH3"), "BH3")
        self.assertIn("M-1", labels)

    def test_monoisotopic_elements_give_one_peak(self):
        peaks = isotope_pattern.isotope_pattern("PF3", min_percent=0)
        self.assertEqual(len(peaks), 1)

    def test_bad_formula(self):
        with self.assertRaises(ValueError):
            isotope_pattern.isotope_pattern("Xx2")


class TestHint(unittest.TestCase):
    def test_no_halogen(self):
        self.assertIsNone(isotope_pattern.halogen_hint("C6H6"))

    def test_chlorine_and_bromine(self):
        hint = isotope_pattern.halogen_hint("CH2BrCl")
        self.assertIn("1 Cl", hint)
        self.assertIn("1 Br", hint)
        self.assertIn("strong M+2, M+4 peaks", hint)


class TestCommandLine(unittest.TestCase):
    def run_main(self, args):
        out = io.StringIO()
        with redirect_stdout(out):
            code = isotope_pattern.main(args)
        return code, out.getvalue()

    def test_prints_pattern(self):
        code, out = self.run_main(["C6H5Br"])
        self.assertEqual(code, 0)
        self.assertIn("Isotope pattern of C6H5Br", out)
        self.assertIn("M+2", out)
        self.assertIn("97.46", out)

    def test_bad_formula_does_not_crash(self):
        code, out = self.run_main(["Xx", "CH4"])
        self.assertIn("Error: Unknown element", out)
        self.assertIn("Isotope pattern of CH4", out)

    def test_no_arguments_prints_usage(self):
        code, out = self.run_main([])
        self.assertEqual(code, 1)
        self.assertIn("Usage", out)


if __name__ == "__main__":
    unittest.main()
