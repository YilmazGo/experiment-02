# Experiment 02 — Reproduction package

Open `materials/experiment_v3.html` in a browser to run the experiment locally. Other available v3 interface variants and the pilot application are retained as materials; their inclusion does not establish which interface each participant used.

## Reproduce the analysis
Use Python 3 (tested with 3.13.5). From this directory run:

```sh
python -m pip install -r requirements.txt
python prepare_data.py
python analysis_experiment.py
python visual_overview.py
python additional_figures.py
```

- `raw_data/`: 22 submitted CSV files, including one duplicate submission. Pilot data are not included in the main analysis.
- `prepare_data.py`: unwraps malformed single-field CSV rows, removes identical duplicate measurements, checks correctness and completeness, and creates `all_results_validated.csv`. No track labels or measured times are changed. Conflicting records fail validation.
- `analysis_experiment.py`: participant-level paired t-tests, 95% confidence intervals, SEM, Cohen's d using the average of the two marginal sample variances, IQR flags and sensitivity analyses.
- `visual_overview.py`: regenerates five PNG figures: accuracy, response-time boxplot, separate Code and Text response-time histograms (common 10-second bins and identical axes; absolute counts), and participant scores.
- `additional_figures.py`: regenerates report Figures 10–14 from the validated and inferential CSV files (task-level mean times, paired confidence intervals, sensitivity p-values, and observed speed–accuracy comparison). The PDF remains unchanged; regenerated plots may differ slightly in visual styling.
- `participant_summary.csv`, `inferential_results.csv`, `flagged_outliers.csv`: generated analysis outputs. Accuracy values in these CSVs are proportions (multiply by 100 for percentages or percentage-point differences); time is in seconds.

The primary time analysis includes correct responses only; sensitivity analyses include all responses or exclude flagged correct responses. No original measurement is removed from raw files. The sample contains 21 participants and 252 task observations.

ChatGPT assisted with HTML/CSS/JavaScript development, task design, Python statistical scripts, figures, report drafting and editing.
