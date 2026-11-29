# Proposed CI files (INERT - deliberately not in `.github/`)
These GitHub Actions workflows and issue templates were drafted for MetaLab Academy. They live here, inside `metalab-academy/`, so that **nothing in the repository's `.github/` directory is touched** and nothing can run or deploy. They have never been run on GitHub.
If the owner later wants CI for MetaLab, copy them to `.github/` ONLY after reviewing that they cannot affect the live Drosie's World website (they only run tests; they contain no deployment steps), then enable them deliberately.
