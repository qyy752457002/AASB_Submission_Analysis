# Dataset Review (English)

## 1) Structure & Coverage

- The dataset is well-structured by question: `q01` to `q35`, each with paired `*_analysis.json` and `*_summary.md`.
- Each question file contains:
  - question metadata,
  - per-organization classification records,
  - thematic synthesis (`themes`),
  - a generated markdown report string (`report`).
- Coverage is broad and consistent overall: **35 question files**, with per-question respondent counts mostly between **100–108**.

## 2) Key Quantitative Signals

- Total classification records across all question files: **3,738**.
- Position distribution:
  - `no_response`: **1,663** (largest class, ~44.5%)
  - `agree`: **952**
  - `qualified_agree`: **539**
  - `disagree`: **420**
  - `qualified_disagree`: **107**
  - `alternative_proposal`: **36**
  - `mixed`: **21**
- Confidence scores are generally high:
  - Mean confidence: **0.9237**
  - Range: **0.62–1.00**

## 3) Content Patterns

- Strong variation in `no_response` rate by question:
  - Highest: `q29` (**85.2%**), `q28` (**82.4%**), `q24` (**78.7%**)
  - Lowest: `q33` (**9.3%**), `q35` (**14.8%**), `q34` (**18.5%**)
- This suggests question-dependent answerability/engagement and likely affects comparability across questions.
- Theme coverage is substantial:
  - `reporting_burden` appears in **35/35** questions,
  - `international_alignment` in **34/35**,
  - `not_for_profit` in **31/35**,
  - `materiality` in **27/35**,
  - `industry_metrics` in **22/35**.

## 4) Data Quality Findings

- **Metadata inconsistency** in `analysis_results.json`:
  - `metadata.total_questions` is **5**, but the dataset clearly contains **35** analyzed questions.
  - `metadata.total_submissions` is **3785**, which does not directly match per-question classification totals (3,738 records across question files), implying this field likely refers to another counting basis.
- **Sparse rationale issue**:
  - There are **396** records where `position = "no_response"` and `key_rationale` is an empty list.
  - This may reduce auditability/explainability for downstream qualitative review.
- Naming consistency is mostly strong:
  - **108 unique organization IDs** detected; almost all follow suffix convention like `_edsr1_...`, with only one outlier format.

## 5) Risks for Analysis/Modeling

- Class imbalance (`no_response` dominance) can bias summary statistics and any supervised modeling.
- High confidence values may look overly optimistic unless calibrated against human validation.
- Question-level heterogeneity (very different `no_response` rates) means raw cross-question comparisons may be misleading without normalization.

## 6) Recommended Improvements

- Fix metadata integrity in `analysis_results.json` (especially `total_questions` and counting definitions).
- Enforce a minimum rationale rule for `no_response` (at least one short justification sentence).
- Add a data dictionary describing each field and how global totals are computed.
- Provide a quality report per question:
  - response rate,
  - class distribution,
  - mean confidence,
  - empty-rationale count.
- For analysis outputs, report both:
  - absolute counts,
  - effective-response metrics excluding `no_response`.

