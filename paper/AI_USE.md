# AI use and author verification

OpenAI Codex drafted the manuscript for Luca Volpi Benowitz, wrote the extraction and plotting script, and assembled the LaTeX project. The first person in the manuscript refers to the author. This log covers manuscript preparation. Luca should add any earlier AI use in study design, software, or analysis before submission.

## Source key

- **Cue** — `docs/design/first-learning-test.md`, `repro/mushroom_body/results/first_learning_6fea97ac91/config.json` and `verdict.json` in the same directory.
- **Synthetic** — `docs/design/synthetic-market-experiment.md` and `repro/mushroom_body/results/synthetic_market_a325e6b206/verdict_phase1.json`.
- **Historical** — `docs/design/phase2-design.md`, `docs/design/phase2-preregistration.md`, `repro/real_market/results/phase2_0777ae92f0dd/verdict.json` and `hashes.json` in that directory.
- **Model** — `docs/reproduction/shiu2024.md`, `docs/reproduction/mushroom_body_check.md`, `docs/design/fast-runner.md`, `docs/design/mb-learning-interface.md`, `docs/design/mbon-valence.md`, and `docs/paper/methods-draft.md`.
- **Frozen code** — tag `phase2-frozen`. The relevant files are `src/flyshi_research/simulator.py`, `src/flyshi_research/learning/{params,encoder,readout,reward,plasticity,first_learning,synthetic_market,real_market}.py`, `src/flyshi_research/evaluation/{calibration,isotonic_comparator}.py`, `src/flyshi_research/realdata/polymarket.py`, and `repro/mushroom_body/{fast_runner,run_first_learning_test,run_synthetic_market_experiment,run_real_market_experiment}.py`. The historical result commit postdates the frozen tag. The author-supplied project address and independence statement are used in the manuscript.

## Section record

| Section | Codex contribution and project sources | Luca's checks before submission |
| --- | --- | --- |
| Abstract | Drafted the question, cue result, comparator definitions, scores, interval direction, and historical scope from Cue, Synthetic, and Historical. | Confirm authorship wording and that the conclusion is scoped to the tested configuration and the registered intervals. |
| Introduction | Wrote bullet prompts from Model and the questions in Synthetic and Historical. Marked the literature claims with citation TODOs. | Read the original model and reinforcement papers and the market-pricing literature. Replace the outline in your own words. |
| Methods | Reconstructed the interface, readout, cue thresholds, synthetic generator, chronological chains, controls, calibration, bootstrap and amendments from Cue, Synthetic, Historical, Frozen code, and `docs/preregistration.md`. Used the Git history to distinguish design dates, code dates, and result commits. | Check the operational dopamine-family labels and signs against your interpretation. Confirm decision-time price semantics and whether scheduled closes could have been edited. Review the distinction between a resolution-ordered training replay and an executable live chronology. |
| Results | Generated the cue bars, both phase tables, interval plot, and reported-only analyses from the three verdicts. Used the historical verdict's exact reading and gross label. Used the design notes for interpretation. | Compare the source JSONs with the generated tables and plots, especially the sign of the paired differences, the separate cue-B gate, the null's direction, and the conditioning of the sensitivity analyses. |
| Discussion | Wrote outline bullets only. Used Cue, Synthetic, Historical and `docs/design/drive-confound.md` to identify interpretation questions. | Read supporting literature, resolve the citation TODOs, and write your own interpretation. The aggregates do not identify a causal explanation for the underperformance. |
| Limitations | Summarized the limitations in the results portions of Synthetic and Historical, the historical design, Cue, and the interface/drive documents. | Verify the biological caveats in original studies. Check the documented history-price and schedule uncertainties and the scope of the series-correlation caveat. |
| Use of AI tools | Described the assistance in this session from the drafting record and this log. | Confirm the full disclosure, including any earlier tools that you used separately. |
| Data and code availability | Used Historical, its manifest, the frozen tag, and your supplied public links. Distinguished public aggregates and hashes from privately held records. | Confirm that the reviewer-access arrangement still applies and that the links are current. |
| References | Transcribed only Shiu et al. from `docs/paper/methods-draft.md`, cross-checked against `docs/reproduction/shiu2024.md`. Marked the BibTeX record `% UNVERIFIED`. | Verify the author list, title, DOI and bibliographic details against the publication. The abbreviated author list follows the repository. No bibliography entry is supplied for TODO. |

## Rebuilding and checking the numbers

Place `paper/` at the root of the public Git checkout with `phase2-frozen` and the result commits present. Run `python3 paper/make_numbers.py`. For a standard LaTeX installation, change to `paper/` and run `pdflatex main`, `bibtex main`, then `pdflatex main` twice. Citation TODOs in the outlines are intentional. The generated TeX figures use LaTeX's vector picture primitives.

All outcome numbers come from the committed aggregate verdicts. The synthetic posterior Brier is reconstructed as trained Brier plus the stored benchmark-minus-trained improvement, using full precision. Protocol constants come from the checked-in configuration, frozen code, or preregistration. The commit table uses the author dates recorded in Git. The non-pass sentence is read as a single string to preserve its original rounding and wording. Regeneration does not read job files, price histories, market IDs, or per-market records and does not run a simulation.

## PDF build

The delivered source uses the standard 10-point article class. The bundled PDF is a review build of the same manuscript text, tables, and figures. The available offline TeX bundle contained the 9-point extended article class and a subset of the Latin Modern fonts. Codex used that class and those fonts in a scratch build, and rendered the single reference from the supplied BibTeX record. A standard article build can paginate differently.
