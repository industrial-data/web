# Ten High

East Quay II · 6:12 · 24 fps

On her first morning at East Quay, Maya Ellis makes a promise to her father. If something seems wrong, she will say it out loud. A truck is waiting and the last ten batches all have high residual solvent. When the evidence points to the agitator, keeping that promise means questioning Tom himself.

[Blender project and rebuild instructions](../blender/ten-high/README.md) · [Concept art](art/) · [Transcript](captions/Recording-script.txt) · [YouTube package](../../youtube/README.md)

## What the records establish

The [pinned dryer CSV](https://github.com/industrial-data/predictor-explainer/blob/3a67b66a9a7b4bf869d0aa6edf544d0ed090cce6/data/dryer_dataset_imanol_et_al_2022.csv) contains 9,269 rows and 71 distinct batch results. Runs 62 through 71 carry the High-Solvent label. The final result is 5.28%. No release limit is inferred.

* At minute 70, batch 12 is cooling, batch 71 is heating and batch 34 is deagglomerating. For visual overlays, [analysis.py](source/analysis.py) uses 31 positions within each phase, preserving the original endpoints and keeping phase transitions separate.
* The forest uses the original observations. Each of ten channels contributes a mean, minimum, maximum, sample standard deviation and coefficient of variation in each phase. That gives 150 features per batch. A zero mean leaves the coefficient undefined.
* A seeded normal noise channel supplies 15 more features. In this 600-tree fit, the heating torque coefficient of variation has 16.62% of total impurity importance. Mean torque during deagglomeration has 5.28%. The highest noise feature has 1.41%. These scores describe one exploratory fit to all 71 batches. The noise comparison provides context for the ranking. It cannot establish significance, predictive accuracy on new batches or causality.
* The team considers whether wetter material could itself raise torque. The cyclic recipe and controller response complicate causal interpretation. The incoming solvent content is unknown. The truck leaves empty and the team loses the order. Torque gives them a possible early warning. They still need to establish the cause. Correcting a problem upstream could reduce waste and avoid extending the drying cycle for every batch. The hold, the lost order and the planned trial are fictional. The study does not measure those savings.

The [RSC chapter](https://books.rsc.org/books/edited-volume/2150/chapter/7858985/Industrial-Data-Science-for-Batch-Reactor) and [preprint, figure 8](https://arxiv.org/abs/2209.09660) inform the investigation. The film credits Salvador García-Muñoz and colleagues for the [industrial case](https://doi.org/10.1021/ie0300023) and [trajectory alignment study](https://doi.org/10.1016/j.jprocont.2011.07.013), and Vallerio and colleagues for [noise screening](https://doi.org/10.1016/j.dche.2026.100290). The feature ranking above is a new calculation for the film.

## Dryer temperature at 2:10

The film separates batch 71 by phase before summarizing its measured dryer temperature. The dashed line marks each mean. Shading extends one sample standard deviation above and below it. The four missing readings at minutes 4–7 leave a gap in the first trace. They are excluded from the calculations.

| Phase | Minutes | Readings | Mean °C | Minimum °C | Maximum °C | Sample SD °C | SD ÷ mean |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Break up cake | 0–46 | 43 | 23.94 | 16.44 | 26.41 | 1.93 | 8.1% |
| Heat | 47–75 | 29 | 61.28 | 28.29 | 86.28 | 17.69 | 28.9% |
| Cool | 76–111 | 36 | 63.08 | 38.94 | 86.23 | 13.51 | 21.4% |

The last column reproduces the model feature calculated on the recorded Celsius scale. It depends on the temperature scale and should only be interpreted as a feature of that encoding. One sensor contributes 15 inputs. Repeating this for ten signals gives 150 columns. Median and interquartile range would be options for a separate robustness check. They are outside this model’s five statistics.
