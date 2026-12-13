# Reproducing the public demo checks

The baseline is GitHub tag [v0.2.2-beta.2](https://github.com/serhanapak/pafta_araci/releases/tag/v0.2.2-beta.2), commit b959355. Use the repository's documented development environment. From the project root run

```sh
PYTHONDONTWRITEBYTECODE=1 python -m pytest -p no:cacheprovider -q testler/test_demo_paftalar.py
```

On macOS the run returned 23 passed. Compare [reference counts](../ornek_pafta/demo/gt.json) with the [assertions](../testler/test_demo_paftalar.py). The four generated plans each specify 18 columns, 31 beams and two wall candidates. The suite also checks label behavior. These are software checks on designed fixtures. They do not estimate field accuracy. No unreleased branch results are included.

## Independent evaluation protocol

Before testing, freeze the version, reader, unit, area and classification rules. Split drawings by project before tuning. Ask two reviewers to annotate element classes and physical footprints independently and resolve discrepancies without seeing predictions. Predeclare distance and overlap thresholds in physical units per class. Match eligible pairs one-to-one with maximum cardinality, breaking ties by minimum total distance. Count unmatched predictions as FP and unmatched references as FN. Record abstentions and unprocessable sheets separately and include missed annotated elements in recall.

Report TP/(TP+FP) and TP/(TP+FN) by class and drawing, with undefined denominators marked unavailable. Publish pooled counts separately from drawing averages, include failure cases and share only authorized synthetic fixtures.
