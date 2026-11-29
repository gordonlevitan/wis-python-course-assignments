# Day 06 – Isotope patterns for the organic formula calculator

## The task
1. Clone the assignment repositories of 2 other students, try to run their day 5 projects, and open an issue with any problems (or suggest a feature).
2. React to the issues other students open on my repository.
3. Copy my day 5 solution to `day06` and extend it with an interesting feature.

## Part 1: reviewing other students' projects
I chose two students whose repositories had no issues yet, cloned them, created a virtual environment for each, installed `requirements.txt`, ran their tests and started their Flask apps.

| Student | Project | What I found | Issue |
|---|---|---|---|
| Joseph Borenstein | Optogenetics light dose calculator | With Python 3.9 (the default `python3` on macOS) `app.py` crashes on import, because `float \| None` needs Python 3.10+. With Python 3.12 all 26 tests pass and the app works. I checked that adding `from __future__ import annotations` fixes it on 3.9 too. I also suggested macOS/Linux commands in the README, which only has Windows ones. | [AllTheWeizer/wis-python-assignments#1](https://github.com/AllTheWeizer/wis-python-assignments/issues/1) |
| Michal Khrizman | Two-way ANOVA (web + desktop GUI) | Everything worked: 6 tests pass and the web app runs. Feature suggestion: the desktop GUI can load an Excel file, but the web app cannot. An upload field on the web page would make both versions equally useful. | [khrizmanmichal/Assignments#1](https://github.com/khrizmanmichal/Assignments/issues/1) |

## Part 2: issues on my repository
No issues have been opened on my repository yet. When one arrives I will answer it there and close it when it is resolved.

## Part 3: the new feature – isotope patterns
### What it does
A molecule does not have just one mass. Most elements have more than one stable isotope (carbon is 98.9% ¹²C and 1.1% ¹³C, chlorine is about 3:1 ³⁵Cl:³⁷Cl, bromine is almost 1:1 ⁷⁹Br:⁸¹Br). In a mass spectrum every compound therefore shows a small group of peaks: M, M+1, M+2, ... Their heights are a fingerprint: chemists use them to see how many carbons, chlorines or bromines a compound has.

The new module [`isotope_pattern.py`](isotope_pattern.py) calculates this pattern from the molecular formula.

```text
$ python3 isotope_pattern.py C6H5Br
Isotope pattern of C6H5Br
peak      m/z   exact mass   rel. %
M         156     155.9575   100.00  ########################################
M+1       157     156.9608     6.55  ###
M+2       158     157.9554    97.46  #######################################
M+3       159     158.9588     6.37  ###
M+4       160     159.9622     0.17
Contains 1 Br (79Br:81Br is about 1:1), so expect a strong M+2 peak.
```

In the web app, the calculator page now also shows the isotope pattern as a bar chart (like a real mass spectrum) and a table, and there is a new JSON endpoint `/api/<formula>/isotopes`, e.g. `/api/C6H4Cl2/isotopes`.

### How it works
- Isotope masses and natural abundances (IUPAC values) for all 12 elements are in [`isotopes.csv`](isotopes.csv).
- The pattern of one atom is its list of isotopes. The pattern of two atoms is every combination of the two, grouped by nominal (integer) mass. This is a *convolution*. Adding the atoms one at a time gives the pattern of the whole molecule.
- For each peak the program also keeps the abundance-weighted exact mass, because a peak like M+1 is really a mix of ¹³C, ¹⁵N, ²H, ¹⁷O ...
- Very small combinations (below 10⁻¹²) are dropped so big molecules stay fast.
- Boron is a special case: ¹⁰B is lighter than the more common ¹¹B, so boron compounds have peaks *below* M (M-1, M-2, ...).

### Checking that the results are right
The new tests in [`test_isotope_pattern.py`](test_isotope_pattern.py) (20 tests) compare the results with known values and with rules that must always hold:

| Compound | Known pattern | Program |
|---|---|---|
| CH₄ | M+1 ≈ 1.1% (one carbon) | 1.1% |
| caffeine C₈H₁₀N₄O₂ | M+1 ≈ 10% | 10.3% |
| bromobenzene C₆H₅Br | M : M+2 ≈ 1 : 1 | 100 : 97.5 |
| dichlorobenzene C₆H₄Cl₂ | M : M+2 : M+4 ≈ 100 : 64 : 10 | 100 : 64.2 : 10.4 |
| CH₂Br₂ | 1 : 2 : 1, middle peak tallest | 51 : 100 : 49 |
| C₆₀ (fullerene) | M+1 ≈ 65% of M | 64.9% |

Other checks: the abundances of each element add up to 1, all peaks together add up to 100% of the molecules, the average of the pattern equals the molecular weight from day03, and the M peak equals the monoisotopic mass. Three new web tests check the chart on the page and the JSON endpoint.

## Files
- [`isotope_pattern.py`](isotope_pattern.py): isotope pattern calculation and its command-line program (new).
- [`isotopes.csv`](isotopes.csv): isotope masses and abundances (new).
- [`test_isotope_pattern.py`](test_isotope_pattern.py): 20 tests for the new feature (new).
- [`app.py`](app.py), [`templates/`](templates): the isotope pattern chart on the calculator page and the `/api/<formula>/isotopes` endpoint (changed).
- [`test_app.py`](test_app.py): 3 new web tests (changed).
- `organic_formula.py`, `elements.csv`, `compounds.csv`, `results.csv`, `test_organic_formula.py`, `test_business_logic.py`: copied from day04 (my day 5 solution), unchanged.
- [`requirements.txt`](requirements.txt): Flask and gunicorn, as in day04. The new feature uses only the Python standard library.

## How to run
```bash
cd day06
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

python3 app.py                               # web app: open http://127.0.0.1:5001
python3 isotope_pattern.py C6H5Br C6H4Cl2    # isotope patterns on the command line
python3 organic_formula.py                   # the old command-line program still works
python3 -m unittest -v                       # all 72 tests
```

All 72 tests pass (49 from day04 + 20 isotope tests + 3 web tests). I ran them with Python 3.9.

## Prompts to AI
I used an AI assistant (Claude Code). My prompt was the day 6 assignment text, and I asked it to keep the issues for the other students short and reasonable.

What the AI did, which I reviewed:
- Picked two students from the course repository whose repositories had no issues yet, ran their projects, and wrote short issues: one problem with a tested fix, and one feature suggestion.
- Suggested the isotope pattern feature, because it builds on the exact mass calculation from day03 and is something chemists really use when reading mass spectra.
- Kept the new code in its own module, so `organic_formula.py` stays unchanged.
- Drew the chart as plain SVG in the HTML template, so no new library (like matplotlib) is needed.
- Tested against textbook patterns (Cl, Br, C₆₀) and against relations that must always be true, not only against its own output.
