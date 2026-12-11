# Dataset versions

## Active version: `polyp_v3`

This is the active audited dataset for the authorized exploratory run. It contains conventional
endoscopy images with one detection class, `polyp`.

| File or folder | Meaning |
|---|---|
| `data.yaml` | YOLO paths and class mapping |
| `images/{train,val,test}` | Materialized image splits |
| `labels/{train,val,test}` | Matching YOLO detection labels; empty files are negatives |
| `masks/{train,val,test}` | Available source masks retained for review |
| `manifest.csv` | One row per source image with provenance, hashes, audit result, similarity group and assigned split |
| `quarantine/` | Copies excluded by audit, grouped by status and reason |
| `reports/summary.json` | Counts, sources, split statistics, and limitations |
| `reports/readiness.json` | Integrity and environment checks plus unresolved blockers |
| `reports/near_duplicate_candidates.csv` | Verified perceptual-similarity pairs for human review |
| `reports/orphan_labels.csv` | Label files without images |
| `reports/quarantine.csv` | Excluded samples and reasons |
| `reports/contact_sheet_*.jpg` | Source/class/positive-negative visual review samples |
| `reports/low_detail_review.jpg` | Lowest-detail samples for manual inspection; they are not automatically rejected |

These splits are provisional because patient and video identifiers are not
available. Similarity grouping reduces obvious leakage but cannot prove patient
independence.

## Superseded version: `polyp_v2`

This version is retained in `../../old_data_trash/datasets/polyp_v2/` as an audit record. Its first perceptual grouping method
allowed transitive similarity chains, creating an overly broad 785-image group.
Do not use it for training. `polyp_v3` adds luminance verification and
complete-linkage grouping to prevent that behavior.

Neither version is a capsule-endoscopy dataset or a confirmed-cancer dataset.
