# Reproducing data in "Adaptive model for rate of penetration prediction based on the dynamic correlation of influencing factors" with a random number generator

**Summary**

- All 56 plotted points of the line chart in Figure 10 (the coefficient of determination R² of each "dynamic analysis round") equal `0.65 + 0.35 * u`, where `u` are consecutive uniform draws (stream positions 1309–1364, 0-based) of the Mersenne Twister seeded with 5489. This is MATLAB's default `rand` stream and NumPy's `RandomState(5489)`.
- The points were read from the vector graphics of the article PDF. The largest difference between a plotted value and the generated one is 1.4e-05 in R² units (about 0.003 pt on the page), within the 5e-05 tolerance of the replay. The values are therefore reproduced to the resolution of the figure, not to printed digits.
- The paper presents these values as prediction accuracies of a dynamic-correlation model on drilling data. It does not say they were simulated, and states no seed or random-number procedure for them.
- The summaries the paper reports about these rounds (93% above the overall accuracy, 65% (36 rounds) above 0.8, mean 0.84) are the ones the 56 generated values give. The reported maximum (0.97) is not.

## Paper

Deng Y., Zhou X., Feng Z., Li X., Li H. "Adaptive model for rate of penetration prediction based on the dynamic correlation of influencing factors." *Frontiers in Big Data* 2026, volume 8, article 1676054. [doi:10.3389/fdata.2025.1676054](https://doi.org/10.3389/fdata.2025.1676054) · [Europe PMC](https://europepmc.org/article/PMC/PMC12812677).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Figure

Figure 10 (page 9) has a line chart and a pie chart. The caption reads "Comparison of the prediction accuracies of dynamic correlation modeling and the overall analysis." The chart plots "Coefficient of determination R" against "Dynamic analysis round" (rounds 1–56) with a legend "Accuracy of dynamic analysis" (blue line with circles) and "Accuract of overall analysis" (dashed red line at 0.705). The text accompanying the figure in the article says the line chart "shows a fluctuating coefficient of determination R² across dynamic analysis rounds, mostly above a dashed red line indicating overall accuracy. The pie chart illustrates that 93% of dynamic analyses exceed overall accuracy, while 7% are lower."

The Results (section 4.2) say: "For dynamic analysis and modeling, 78 data points were used in each analysis; therefore, 55 data points were used for training, and 23 data points were randomly selected. The modeling analysis results are shown in Figure 10." and "In different rounds of dynamic correlation prediction, the accuracy of 93% achieved by the dynamic analysis model was higher than that for the overall analysis, and the prediction accuracy of 65% (36 times) exceeded 0.8, meeting the standard required for daily application." The Data availability statement reads: "The original contributions presented in the study are included in the article/supplementary material, further inquiries can be directed to the corresponding author." The article has no supplementary file, and no data table for Figure 10. The article does not name the software used. The figure's styling (axes, fonts, default colours) looks like a MATLAB export, so the replay is given in MATLAB and Python.

## Finding

The points of Figure 10 equal the following program's `r2`. In a fresh MATLAB session it is the Mersenne Twister with seed 5489; the 1309 earlier draws are not accounted for (see *Not explained*):

```matlab
rng('default')                   % MATLAB's startup state: Mersenne Twister, seed 5489
rand(1309,1);                    % 1309 earlier draws, discarded
r2 = 0.65 + 0.35*rand(56,1);     % "Coefficient of determination R", rounds 1-56 of Figure 10
```

- The 56 values are uniform draws between 0.65 and 1.0 (`0.65 + 0.35 u`; a fit of the plotted values on the draws gives 0.65000 and 0.35000). The y axis of the figure ends at 1.0.
- They are draws 1309–1364 (0-based) of one stream, in plotted order (round 1 = draw 1309). Nothing else in the figure is a draw: the dashed line at 0.705 is the "overall" accuracy, whose value the text gives as 0.71.
- Every one of the 56 points is reproduced; none is left over. Other stream offsets of the same seed give at most 2 of 56 (`checks.py`, item 4).
- The values are read off the figure, so they carry the figure's resolution (about 1e-5 in R²); they are not printed numbers. The replay therefore compares within 5e-05 and says so in its output line.

Run `python replay.py` (NumPy only), or `replay.m` in MATLAB or GNU Octave. They print:

`56 of 56 plotted R2 values reproduced within 5e-05.` (`replay.m`: `... in MATLAB/Octave.`)

### Published vs generated values

"Published" is the value of each plotted point as read off Figure 10 in the article PDF by `extract_figure_points.py` (the y axis is calibrated from its tick marks). "Generated" is `0.65 + 0.35 u` as above. Rounds 9–52 are in `compare.csv`.

| Dynamic analysis round | stream position (0-based) | Coefficient of determination R², published | R², generated | published − generated |
|---:|---:|---:|---:|---:|
| 1 | 1309 | 0.95245 | 0.95245 | -1.2e-06 |
| 2 | 1310 | 0.78610 | 0.78611 | -4.6e-06 |
| 3 | 1311 | 0.80916 | 0.80916 | -1.3e-06 |
| 4 | 1312 | 0.73634 | 0.73634 | -2.2e-06 |
| 5 | 1313 | 0.92455 | 0.92455 | -1.5e-06 |
| 6 | 1314 | 0.95899 | 0.95899 | -2.6e-07 |
| 7 | 1315 | 0.96980 | 0.96980 | +1.5e-06 |
| 8 | 1316 | 0.84540 | 0.84540 | -2.7e-06 |
| … | … | … | … | … |
| 53 | 1361 | 0.88015 | 0.88014 | +1.2e-05 |
| 54 | 1362 | 0.98283 | 0.98282 | +1.3e-05 |
| 55 | 1363 | 0.90284 | 0.90282 | +1.4e-05 |
| 56 | 1364 | 0.79004 | 0.79003 | +1.1e-05 |

## Figure overlays

Red ring: published point the generator reproduces; black `+`: the generated value; grey ring: point not reproduced (none).

![Figure 10: 56 of 56 points reproduced](overlays/figure_10_overlay.png)

Figure 10 of Deng et al. 2026 (CC BY 4.0), with markers added.

## Supporting observations

`python checks.py` prints all of these.

1. **Calibration.** The 8 y-axis ticks (0.3–1.0) fit a line to within 1.3e-06 in R²; one R² unit is 220.4 pt. The 56 points sit at whole rounds to within 6.4e-04.
2. **Round constants.** A least-squares fit of the plotted values on the draws gives `0.65000 + 0.35000 u`, with largest residual 9.3e-06.
3. **Tolerance.** 56 of 56 are within 1.5e-05 of the generated value; 48 of 56 within 1e-05.
4. **Specificity.** Over offsets 0–29,943 of the seed-5489 stream, offset 1309 gives 56 of 56 and the best other offset 2 of 56. Ten other common seeds (0, 1, 2, 7, 42, 123, 1234, 2024, 2025, 12345) give a largest correlation of 0.49–0.60 between any 56-draw window and the plotted values.
5. **Summaries the paper reports, recomputed from the 56 plotted values.**
   - 52 of 56 rounds (92.9%) lie above the dashed line at 0.705; the text and pie chart say 93%, 7% lower.
   - 36 of 56 rounds (64.3%) exceed 0.8; the text says "65% (36 times)" and Table 4 gives 65% for MLP.
   - Mean R² 0.842; Table 4 gives 0.84 for MLP.
   - Maximum R² 0.983; Table 4 gives 0.97 for MLP. This one differs.
   - Minimum 0.657. The section on Figure 5 says "Twelve to fourteen rounds" per well for 4 wells (48–56 rounds); Figure 10 has 56.

## Technical notes


## Not explained

- **The 1309 draws before the first plotted value.** Whatever consumed them is unknown. No other figure of the paper was found to use this stream, but few could be tested (see Open checks).
- **Maximum R² in Table 4 (0.97)** is below the largest plotted value (0.983).
- **"65% (36 times)"**: 36 of 56 is 64.3%.
- **Why the values equal a generator's output.** The paper reports no simulation, seed or random procedure for the plotted accuracies; the "randomly selected" test points in each round are described, but their effect on R² is not.

## Open checks

- Table 4's other algorithms (Random Forest, XGBoost, LSTM: averages 0.83, 0.87, 0.80; maxima 0.92, 0.98, 0.87) were not tested against generated values; they come from round-level results that the paper does not show.
- Figures 5–9 and 11 are embedded images in the PDF, so their values cannot be read exactly; if the authors share the data behind them, they could be checked against the 1309 earlier draws. The vector plots of Figures 2 and 3 were not tested here beyond the screen's own run, which reported only Figure 10.
- Individual R² values per round are not given in any table; the authors could supply the underlying round-by-round results.
- No earlier version of this work (thesis, preprint) was searched for in this reproduction.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access PDF screen, 2026-11-20).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- The repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | https://pmc-oa-opendata.s3.amazonaws.com/PMC12812677.1/PMC12812677.1.pdf [page 9], y 'p9-fam1' | `np.random.seed(5489)`, then `383.64031595377395 + -77.14068606254976 * np.random.random_sample(1365)` | `rng('default')`, then `383.64031595377395 + -77.14068606254976 * rand(1365, 1)` | 1309–1364 | 0 of 55 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **MATLAB.** `rng(seed); rand` gives the same stream as NumPy's `RandomState(seed).random_sample`;
  `rng('default')` is seed 5489. `replay.m` runs in MATLAB and in GNU Octave (Octave loads the
  MT19937 state file).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `Frontiers-in-Big-Data-2026-PMC12812677-10.3389--fdata.2025.1676054-rop-prediction-r2-rounds.csv` | the 56 plotted points of Figure 10: round, PDF coordinates, R² read off the y axis |
| `axes.csv` | tick marks used for the calibration and the dashed overall-accuracy line |
| `extract_figure_points.py` | reads the points and ticks from `sources/10.3389--fdata.2025.1676054.pdf` (not distributed) |
| `replay.py` | regenerates the values with NumPy and compares them; writes `compare.csv` |
| `replay.m`, `mt19937_seed5489_state.txt` | the same recipe in MATLAB or GNU Octave |
| `checks.py` | the supporting observations |
| `make_overlays.py`, `overlays/` | the figure overlay |
| `compare.csv` | published, generated and difference for each point |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.m` (MATLAB/Octave), and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
octave --no-gui --quiet replay.m
python extract_figure_points.py   # needs sources/10.3389--fdata.2025.1676054.pdf
python make_overlays.py
cd rngdetect_replay_kit && python replay.py && octave --no-gui --quiet replay.m
```

**Funding stated** (Funding). "The author(s) declared that financial support was not received for this work and/or its publication."
