# The Fourth Point · Engineering review

[Watch the film](The%20Fourth%20Point%20-%20Blender.mp4) · [Inspect the instruments](assets/dial-audit.csv) · [Open the project](The%20Fourth%20Point.blend)

## The pilot decision

The [12-run design](assets/two-factor.csv) at [01:19](The%20Fourth%20Point%20-%20Blender.mp4#t=79) covers the operating range with four corners and four face midpoints. Four additional, independent runs at the centre bring the total to 12 runs at nine unique settings. A repeat here means running the pilot again at the same set points. Reading one sample four times would measure a different source of variation.

For two continuous factors, the [full quadratic](https://www.itl.nist.gov/div898/handbook/pri/section3/pri336.htm) has six terms, 1, x, y, xy, x² and y². Six well-placed points are the algebraic minimum and leave zero residual degrees of freedom. In the film’s [face-centred design](https://www.itl.nist.gov/div898/handbook/pri/section3/pri3361.htm), local factor levels −1, 0 and +1 represent low, mid and high. The 12-run plan gives six residual degrees of freedom, three from pure error and three from lack of fit.

At [01:41](The%20Fourth%20Point%20-%20Blender.mp4#t=101.5) Elena keeps one centre run to check **curvature**. With temperature fixed at its midpoint, the team can compare the centre response with the average of the low- and high-flow responses. The same check works for temperature at mid-flow. A departure from the straight line through the two end responses suggests curvature along that axis.

Removing only the three extra centre runs retains all nine settings. The reduced design has rank six and three residual degrees of freedom. It has no replicated settings for a separate estimate of pure error. The team has material for four trials, leaving a shortfall of five. Even the six-run algebraic minimum exceeds that budget.

At pilot scale the fictional rig is at steady state, with no external disturbances and precise, recently calibrated sensors. The team expects little scatter. Calibration alone cannot establish repeatability across runs, sampling or laboratory assays. They defer confirmation until more material is available.

## An adaptive fourth trial

At [01:55](The%20Fourth%20Point%20-%20Blender.mp4#t=115.7) the team places three well-separated settings in a triangle. At [02:34](The%20Fourth%20Point%20-%20Blender.mp4#t=154.1) the Gaussian process supplies a tentative map. Pale areas indicate higher posterior uncertainty. The team could explore those areas. With one trial left, it chooses exploitation, taking the highest predicted mean among the three available new settings. This is a constrained choice. A different set of candidates or a different prior could select another point. See the [Gaussian process tutorial on exploration and exploitation](https://www.sciencedirect.com/science/article/pii/S0022249617302158).

| Simulated trial | Flow X1 | Temperature X2 | Score |
| --- | ---: | ---: | ---: |
| 01 | −1.10 | +2.88 | 0.628682 |
| 02 | +0.50 | +0.06 | 0.798575 |
| 03 | +1.75 | +1.39 | 0.630272 |
| 04 | +0.50 | +0.67 | 0.933042 |

The [film calculation](experiment.py) uses a Matérn 5/2 covariance with unit variance, a fixed length of 1.5 in both equal-width coded ranges, sample-mean centring and a diagonal regularizer of 0.000001. The display uses relative uncertainty. The three observations cannot estimate a separate length scale for each factor reliably. The film uses the notebook’s benchmark for a new fictional sequence, separate from the study’s nine starting points.

At [04:35](The%20Fourth%20Point%20-%20Blender.mp4#t=275.6), the operator has three allowed flow presets at one new temperature, +0.67. The [candidate table](assets/pilot.csv) gives A at −1.50 a forecast of 0.71098, B at +0.50 a forecast of 0.75780 and C at +1.50 a forecast of 0.69367. B is inside the triangle. Even B falls below the best measured score. The aim is to find a new setting above 0.90. The story assumes the team accepts the risk of using the last material. The model sees only the first three scores before selection.

At [04:59](The%20Fourth%20Point%20-%20Blender.mp4#t=299.2), the dials move from trial 03 to trial 04. Trial 04 uses trial 02’s flow and a higher temperature. The readouts are coded commands. Actual operating ranges, heating duty and settling time are unspecified. At [05:08](The%20Fourth%20Point%20-%20Blender.mp4#t=308.5) the lab result of 0.93 supersedes the forecast of 0.76. The team has spent its four-run budget and met the goal for further validation. The production vessel remains empty while repeat and neighbouring trials await more material.

## Data behind the coating visuals

The [companion notebook](https://github.com/industrial-data/all-you-need-is-noise/blob/0ec78fd4aa2c0cab0c202f1211190cb835c24a40/04_Act_Learning/python/reproduce_figures_15_16_17_active_learning.ipynb) supplies the base response for the coating simulation. The film uses the clean version, with no added response noise. The visible charts label X1 as flow, X2 as temperature and X3 as the deliberately irrelevant factor. A separate random input is redrawn for each forest fit. The coating, operating conditions, settings, threshold and decisions are fictional.

### Where the peak falls

For the coating illustration, subtract (0, 1) from the pilot coordinates, rotate that input vector 18.5° counterclockwise, scale its components by 1.14 and 1.35 respectively, and add (0.43, 1.82). Evaluate the notebook response at the resulting coordinates. These transformations rotate, shift and change the width of the response relative to the pilot axes. The operating window stays fixed.

We deliberately chose an example in which the corners and centre miss the high-scoring region. We placed trial two at (+0.50, +0.06) and kept the same Gaussian process assumptions. This gives a 0.76 forecast at (+0.50, +0.67). The model selects this setting using only the three initial measurements. The separate forest rankings and the archived Gaussian process data retain their original coordinates.

In the [closing plot](assets/grid.jpg), squares mark the [nine fixed settings](assets/fixed-comparison.csv), calculated after the pilot choice. The highest corner is 0.6220. The centre is 0.6388 and the best edge midpoint is 0.5821. The maximum of 1 occurs at (0.2814, 0.2653). Trial four clears the validation threshold but misses that maximum. The fixed grid samples the range to estimate curvature and interaction. A fitted response surface can suggest additional settings between those samples. This constructed example cannot establish which method performs better across processes.

## What the camera shows

* [00:36 · T-04](The%20Fourth%20Point%20-%20Blender.mp4#t=36.1) has a skirt, anchor ring, insulated shell, top drive and gallery access. The model uses a 3.2 m internal diameter and 6.0 m straight wall for a 40,000 L working vessel, following the dimensional precedent of [Perry U2451](https://www.perry-equipment.com/en-GB/equipment/8082235-40000-l-vertical-insulated-stainless-steel-mixing-tank). The straight cylinder alone encloses π × 1.6² × 6 = 48.25 m³. Working capacity, geometric volume and current inventory are three different quantities. Inventory remains zero.
* [00:50 · Pilot skid](The%20Fourth%20Point%20-%20Blender.mp4#t=50) has its own jacketed vessel and lid drive. Follow the lower outlet to the inline head, up through the flow cell and back through the lid. Two service connections serve the jacket. The external circulation layout draws on the [IKA magic PLANT inline arrangement, p. 8](https://www.ika.com/ika/pdf/flyer-catalog/202303_MagicPlant_IWS_EN.pdf#page=8). The pilot circuit has no path to charge T-04. These models illustrate equipment arrangement. They omit detailed utilities, instrumentation and internal design.
* [02:25 · Samples](The%20Fourth%20Point%20-%20Blender.mp4#t=145.7) occupy positions 01, 02 and 03 in sequence. The fourth slot remains free until trial four. The [lab display](The%20Fourth%20Point%20-%20Blender.mp4#t=309) reveals the confirmed result after the fourth sample arrives.
* [04:20 · Archive](The%20Fourth%20Point%20-%20Blender.mp4#t=260) has 320 mm of drawer travel. The [approval](The%20Fourth%20Point%20-%20Blender.mp4#t=270.2) is a fictional R. Shaw signature with tapered ink strokes on the paper.

## Key, ring and fob

In the [opening](The%20Fourth%20Point%20-%20Blender.mp4#t=1.5) and [handover](The%20Fourth%20Point%20-%20Blender.mp4#t=337.85), separate brass eyes on the key and tag capture two turns of 1.38 mm steel wire. The centreline radius of the split ring is 12.5 mm and the turn pitch is 1.44 mm. The wire is swept around a helix, so the two ends of the coil remain visible.

[The linkage solver](linkage.py) prescribes the fingertip and tag motion. It integrates the two trailing bodies at 32 steps per picture, using mass, rotational inertia, friction on the key and damping at the eyes. Gravity settles the split ring against the desk during one second of simulation before the first exposure. The ring, key and tag stay at rest for all 79 opening frames as the camera moves. The key first moves when Leo pulls the tag during the handover. Masses and friction are animation assumptions. The two eyes act as idealised pivots, with no simulation of steel bending. In the [saved pose measurements](assets/linkage.csv), the wire clears both eyes throughout the pull. The minimum modelled wire-to-desk gap is 0.01 mm.

## Ferry and river

The ferry travels at 2.58 m/s over ground through an assumed 0.38 m/s following current. The [estuary mesh](estuary.py) combines ten directional waves, with wavelengths from 0.82 to 10.4 m, at an assumed depth of 6 m. The frequency follows the [linear gravity-wave relation with a current](https://airsea.ucsd.edu/wp-content/uploads/sites/10/2019/09/Janssen_2004.pdf#page=26). The calculation subtracts the vessel velocity because the mesh follows the ship. The short surface ripples drift with the current. The bow crests and stern wash stay aligned with the hull.

A sample grid over the waterplane sets the ferry’s heave, roll and pitch. The [whole crossing](The%20Fourth%20Point%20-%20Blender.mp4#t=365.3) uses one clock, including the time spent cutting back to Tom and Maya. This is a linear-wave approximation with an illustrative wake and foam field. A full hydrodynamic calculation would also need the hull lines and loading.

## Screening factors with noise

At [03:08](The%20Fourth%20Point%20-%20Blender.mp4#t=188.15), the column example shows four conditional prediction profiles next to the four-input, three-hidden-unit network. The curves follow the supplied profiler image at pressure difference 0, flow 300, temperature 135 and random noise −0.408, with yield displayed as 70.55. Varying the random input leaves the other three inputs fixed. The weak change illustrates the supplied example. The curves are illustrative reconstructions from the screenshot. The trained network and fitted weights were unavailable. These are one-at-a-time profiles, distinct from partial dependence averaged over observations.

At [03:18](The%20Fourth%20Point%20-%20Blender.mp4#t=198.5), the [refit sequence](work/The%20Fourth%20Point%20-%20noise.mp4) switches to a separate three-factor I-optimal response surface study. The [table](assets/refits.jpg) shows runs 5–9 of 16. The three coded factors and scores come from the [design workbook](https://github.com/industrial-data/all-you-need-is-noise/blob/0ec78fd4aa2c0cab0c202f1211190cb835c24a40/03_DoE/DoEs_results_bootstrap_analysis.xlsx). X3 is a fixed column of settings for a deliberately irrelevant factor. The gold column is a separate random input.

Each of the 1,000 forest fits uses the same 16 observations and 16 new independent standard normal values, one per row. Repeating the comparison reduces reliance on a single chance correlation. Uncertainty from having only 16 observations remains. The archive reports each fit’s importance shares. The [illustrated draws](assets/refits.json) use a reproducible random seed because the original sequence of noise values is unavailable. The histograms and counts come directly from the archived fits.

The [four histograms](study.cjs) use a common horizontal importance scale with two-percentage-point bins. Each row is scaled to its own peak. Each vertical marker is a median. [Paired counts](assets/noise-ranks.csv) compare the noise feature with each factor in the same fit. Noise outranks X2 in 60 fits, X1 in 517 and X3 in all 1,000. Flow (X1) affects the simulated score. If the experiment misses settings where changing flow matters most, its estimated importance can be small. The near tie with noise warrants checking where the points fell before dropping flow. The rankings alone cannot establish why the fit gave flow little weight. X3 has no effect by construction.

At [03:48](The%20Fourth%20Point%20-%20Blender.mp4#t=228.1), a separate Gaussian process study includes an inert input. The plot follows one archived simulation with nine initial points. Its dummy length scale hits the upper bound of 10. A large length indicates weak sensitivity on comparable input scales. Consistent similarity to the dummy calls for review before using more trials on that direction. Limits, scaling and the locations already sampled can affect that diagnostic.

At [04:05](The%20Fourth%20Point%20-%20Blender.mp4#t=245) Tom asks about stopping. The pilot stops when a measurement meets the goal or material runs out. With more observations, the team can also review whether further changes carry meaningful signal. Four points alone cannot show that the search has converged. The [workbook check](check_study.py) regenerates the paired counts from the [source workbook](https://github.com/industrial-data/all-you-need-is-noise/blob/0ec78fd4aa2c0cab0c202f1211190cb835c24a40/03_DoE/results/Doe_rossenbrock_contributions_1000_sims.xlsx) and checks all 100 active-learning responses. See the [paper and licence](../../the-fourth-point/README.md#which-measurements-are-in-the-film).

## Verification

[Blender checks](check.py) read the saved transforms and visible digits at all 109 frames of shots 37 and 77. They compare both pointers to the data, test sample order and reveal timing, drawer travel, fingertip contact, ferry position and camera motion. [Movie checks](verify.py) separately decode the cut, compare captions and test the audio packets. These checks cover the depicted geometry, values and edit. They provide no plant design certification or physical process validation.
