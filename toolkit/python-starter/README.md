# Scientific Python starter

Copy this directory, including its dotfiles, into a new project root. Use Python 3.11 or newer.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m pip install --no-deps -e .
python -m pytest -q
python -c 'from research_example import wavelength_nm_to_m; print(wavelength_nm_to_m(500))'
```

The example in `src/research_example/` converts a positive wavelength in nanometres to metres. The tests in `tests/` check a known conversion and invalid measurements. Replace the example with your own research functions, document their units and assumptions, and derive expected values independently. Store confidential data outside version control.

Adapt `AGENTS.md` for your project. GitHub Actions runs the tests on pushes and pull requests when `.github/workflows/tests.yml` is at the root of your new repository.
