# Requirement-to-paper compliance matrix

**Important.** The official guide (`Computational_Science_Final_Project_Guide(4).docx`) was **not readable** when this paper was produced: access to the Downloads folder was refused, and the file is not in the repository. The requirements below come from what the project's own documentation records about the guide (`documentation/HEARTLAB_Research_Documentation.md`, which cites the guide's eight required ACM sections, "project guide goal 4", the verification/validation requirement, the "relax at least one assumption" requirement, and the recommended contribution table) and from the textbook specification (Gordon & Guilfoos 2017, §14.3.6) as summarised there. **Re-check every row against the guide before submission**, in particular formatting rules, page limits and the grading rubric, which could not be seen.

Status key: ✅ addressed · ⚠️ addressed with a stated limitation · ❌ not done · ❓ cannot be verified without the guide

| # | Requirement (source) | Where in the paper | Status | Remaining limitation |
|---|---|---|---|---|
| 1 | ACM paper format (project docs) | Whole document: ACM-style title block, abstract, CCS concepts, keywords, numbered sections, ACM-format numbered references | ⚠️ | Built as a single-column Word document in ACM style, not with the official ACM template (`acmart` / ACM Word template). If the guide demands the official template, paste the content into it. |
| 2 | Section 1: Introduction | §1 (background, problem, objectives, RQ1–RQ5, related work, contributions) | ✅ | - |
| 3 | Section 2: Conceptual Model of the System | §2, Figure 1 | ✅ | - |
| 4 | Section 3: Assumptions, Variables, and Relationships | §3.1 data preparation (six steps), §3.2 Tables 1–3, §3.3 Eqs. (1)–(6), §3.4 diagnostic measures Eqs. (7)–(8), §3.5 Table 4 assumptions A1–A12 | ✅ | - |
| 5 | Section 4: Python Program Code | §4.1–4.6: architecture (Fig. 3), estimation, scenario simulation, input validation (Table 5), Monte Carlo algorithm, sensitivity design, testing; Appendix A environment | ✅ | Code excerpts only. The paper names no project files, as requested. Check whether the guide wants a full listing. |
| 6 | Section 5: Discussion of Results | §5.1–5.4, Tables 6–8, Figure 4 | ✅ | - |
| 7 | Section 6: Validation, Analysis, and Reporting | §6.1 verification (Table 9), §6.2 LOOCV (Table 10), §6.3 diagnostics (Table 11, Fig. 5), §6.4 influential observations (Table 12), §6.5 robustness refit (Table 13), §6.6 sensitivity and Monte Carlo (Table 14, Figs. 6–7), §6.7 limitations | ✅ | API and browser tests were not rerun (§6.1). |
| 8 | Section 7: Conclusion | §7 | ✅ | - |
| 9 | Section 8: Complete references | References [1]–[21] | ✅ | All verified against publisher/indexing pages (Nov 2026). The textbook companion handout is not cited because it could not be accessed. |
| 10 | Empirical model: multiple linear regression of heart-disease rate on smoking, obesity, inactivity, fruit/vegetable intake (§14.3.6) | Eq. (1), Table 6, Eq. (9) | ✅ | Implemented exactly as specified; not replaced. |
| 11 | Identify significant factors | §5.2, Table 6, Figure 4 | ✅ | - |
| 12 | Simulate changes in significant factors | §5.3, Table 7 | ✅ | - |
| 13 | Cigarette-price scenario (Bader et al. 2011) | §5.4, Table 8, Eqs. (4)–(5) | ⚠️ | Prevalence elasticity is an assumption (no sourced value); stated throughout. |
| 14 | Sensitivity analysis ("project guide goal 4") | §6.6, Figure 6, Table 14 | ✅ | - |
| 15 | Verify the code and validate the model | §6.1–6.4 | ⚠️ | No external reference results to compare against (dataset is not the textbook file). |
| 16 | Relax at least one assumption via an added component | Table 4 (A2, A6, A8), §4.4 Monte Carlo, §6.5 refit, §6.6 | ✅ | - |
| 17 | Optional: rebuild with 2014–2015 data | §6.7 item 7 | ❌ | Not implemented: no comparable dataset obtained. |
| 18 | Data warning: exclude label and total rows | §3.1 | ✅ | - |
| 19 | Group member contributions table (recommended) | Appendix B | ⚠️ | Placeholder; group must fill in. |
| 20 | Author names, course, instructor | Title block | ⚠️ | Placeholders `[Author 1 name]` etc.; group must fill in. |
| 21 | Formatting specifications (fonts, length, citation style) | - | ❓ | Guide not readable. Paper uses ACM numbered citations, 11 pt serif body, 1-inch margins, 23 pages. |
| 22 | Grading rubric | - | ❓ | Guide not readable. |
| 23 | Data provenance documented | §3.1, §6.7 item 3 | ⚠️ | The specific CDC source tables for each column are not recorded in the dataset; the group should add them if known. |

## Numerical checks performed

- Full model refitted from the raw CSV through the project's code and an independent NumPy solver: coefficients agree to 2.8 × 10⁻¹³; R², F and p-values identical.
- Regenerated results match the stored `results/model_summary.json` to floating-point rounding.
- Every number quoted in the paper is in `paper/analysis/paper_numbers.json` or `paper/tables/*.csv`, produced by `paper/analysis/paper_analysis.py`.
- Policy table recomputed by hand from Eq. (5) (e.g. 4.9395 × 23.2118 × 0.4 × 0.5 = 22.93).
- One rounding error in the earlier research documentation was corrected: the 10 % / E_s = −0.1 interval lower bound is −2.27, not −2.28.
- The earlier documentation's conclusion said "104 automated tests" while its body and the README say 117; the paper reports only what was rerun here (89 of 90 unit/integration tests passed; the one failure was environmental).

## Revision 2 (27 Nov 2026)

- Full re-audit of every number against the recomputed outputs; no discrepancies found.
- All project file names, paths and module names removed from the paper text, captions and figures (Figure 3 redrawn with stage names and outputs only).
- No em dashes anywhere in the paper; empty table cells now read "n/a".
- Added detail: six-step data preparation, correlation matrix, standardized coefficients, diagnostic formulas (leverage, Cook's D, VIF, HC3, PRESS), input-validation rules, Monte Carlo algorithm, one-point and one-SD scenario table, verification, leave-one-out, diagnostics, influence and Monte Carlo tables, and an environment appendix in place of the command listing.
