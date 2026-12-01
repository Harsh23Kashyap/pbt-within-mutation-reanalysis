# tests

Unit tests for the estimators, the runners' guards and a smoke run of the extension stage. They do not need the released CSV.

Run from the package folder after building the environment:

`environment/.venv/bin/python -B -m pytest -q -p no:cacheprovider tests`

Expected: 28 passed (3 warnings, raised inside statsmodels model fitting).
