# Tests

Run from the repository root:

```bash
make test
```

The suite in `test_pipeline.py` checks the properties the methodology depends on,
using small synthetic series rather than the real data, so it runs in seconds and
needs no network access.

| Area | What is checked |
|---|---|
| Rolling slope | Recovers a known slope; undefined until the window fills |
| Target | Correct log ratio; undefined rather than infinite when a term is absent at either end of the horizon; undefined beyond the end of the series |
| Leakage | Features at year *t* are unaffected by changing values after *t* |
| Filtering | Removes undefined targets and keywords with too little history |
| Splits | Training targets never fall inside the test window; train and test do not overlap |
| Drift correction | Estimated from training rows only |
| Registry | The declared features match those engineered |