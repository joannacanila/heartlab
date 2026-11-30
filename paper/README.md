# HEARTLAB research paper

| File | What it is |
|---|---|
| `research_paper.pdf` | Final paper (23 pages, rendered from the DOCX) |
| `research_paper.docx` | Editable paper; equations are native Word equations |
| `research_paper.md` | Source text (pandoc Markdown); edit this and rebuild |
| `COMPLIANCE.md` | Requirement-to-paper checklist and open items |
| `figures/` | Figures 1–7 as 300-dpi PNG and vector PDF |
| `tables/` | CSV tables behind every table in the paper |
| `analysis/paper_analysis.py` | Recomputes every quoted number → `tables/`, `analysis/paper_numbers.json` |
| `analysis/make_figures.py` | Draws Figures 1–7 from the data and the fitted model |
| `build_paper.py` | Markdown → DOCX (pandoc + python-docx styling) → PDF (LibreOffice) |

## Rebuild

From the HEARTLAB root:

```bash
.venv/bin/python -m paper.analysis.paper_analysis
.venv/bin/python -m paper.analysis.make_figures
cd paper && ../.venv/bin/python build_paper.py   # needs pandoc and LibreOffice on PATH
```

## Figures

| File | Content |
|---|---|
| `figure_01_conceptual_model` | Regression and the price pathway (A sourced, B assumed, C link) |
| `figure_02_bivariate_relationships` | CHD rate vs each risk factor, with r and p |
| `figure_03_computational_workflow` | Five-stage computational pipeline |
| `figure_04_coefficients` | Standardized coefficients, classical vs HC3 95% CIs |
| `figure_05_diagnostics` | Observed vs fitted, residual Q–Q, influence plot |
| `figure_06_sensitivity` | Tornado (±1 SD) and price × elasticity grid |
| `figure_07_monte_carlo` | ΔŶ distributions for a 20% price rise |

## Before submission

- Fill in author names, course, instructor (title block) and the contribution table (Appendix B).
- Check `COMPLIANCE.md` against the official project guide, which could not be read when this paper was produced.
