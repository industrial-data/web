# Three Points · Visual and technical references

[Watch the English comparison](Three%20Points%20-%20Blender.mp4) · [Production notes](README.md) · [Original artwork](../../three-points/art/README.md)

East Quay is fictional. Its process unit was built for the camera in Blender. The references below inform the equipment connections, visible hardware and motion. They do not establish the layout, materials, dimensions, ratings or operating limits of any real site. All pictures in this folder are local production assets. External photographs and drawings stay with their publishers.

## What to look for

| Time | Picture and story | Reference and use |
| --- | --- | --- |
| [00:01](Three%20Points%20-%20Blender.mp4#t=1.9) | A continuous column rises above the pipeways. The camera moves from the distant site to the access structure. | [Taiyo Oil, Shikoku refinery photographs](https://www.taiyooil.net/corporate/business/shikoku/capacity/) for the proportions of the shell, service platforms and surrounding lines. The [twilight panel](../../three-points/art/twilight.png) sets the palette. |
| [00:06](Three%20Points%20-%20Blender.mp4#t=6.15) | Elena calls Tom from the column. She wears a white hard hat, clear wraparound glasses and helmet-mounted ear cups. Both engineers wear that equipment on the gallery at the end. | [3M hearing conservation cover photo](https://multimedia.3m.com/mws/media/1572946O/3m-hearing-conservation.pdf#page=1) and [helmet configuration photographs](https://multimedia.3m.com/mws/media/2002116O/3m-g3000-hard-hats-applications-and-configurations-guide-english.pdf#page=4) for the mounting arms, cup placement and clearance at the temples. The props carry no manufacturer identification or protection rating. |
| [00:37](Three%20Points%20-%20Blender.mp4#t=37.5) | Tom is an experienced engineer whose daughter is starting an apprenticeship. | [Control-room board](../../three-points/art/control-room.png) for the close-ups. The older face, gray hair and beard follow the revised direction. The hairline follows each ear and the sideburns are rooted on the face mesh. |
| [00:49](Three%20Points%20-%20Blender.mp4#t=49) and [01:30](Three%20Points%20-%20Blender.mp4#t=90) | The traveling camera passes the service rack and later looks down on the column head. | [EPA public filing, Figure 4 and process description](https://epawebapp.epa.ie/licences/lic_eDMS/090151b2800afa48.pdf#page=10) for the process paths. [Chemical process design, elevation drawing](https://ptgmedia.pearsoncmg.com/images/9780132618120/samplepages/0132618125_sample.pdf#page=69) for the relationship between column and reboiler. |
| [02:49](Three%20Points%20-%20Blender.mp4#t=169.7) | A recessed sight glass reveals the liquid surface and vapor in the vessel. | [Papenmeier Lumiglas round fitting](https://www.papenmeier-lumiglas.de/en/produkt/lumiglas-sight-glass-fitting-round-din-28120-or-similar/) for the weld neck, gasket, cover flange and fasteners. The [notebook board](../../three-points/art/notebook.png) supplies the warm amber light. |
| [02:53](Three%20Points%20-%20Blender.mp4#t=173.1) | The pressure indicator moves from 100.00 to 91.98 on a relative scale. | [WIKA instrument assembly drawing](https://www.wika.com/media/Operating-instructions/Additional-operating-instructions/Non-Ex/ai_emicogauge_en_de_fr_es.pdf#page=5) for the bottom connection and isolation hardware. The combination of an analog pointer and a digital percentage is a custom illustration for the [pressure sequence](../../three-points/art/pressure.png). |
| [04:24](Three%20Points%20-%20Blender.mp4#t=264.4) | Elena and Tom look past the guardrail at the unit and rising sun. | [Morning board](../../three-points/art/sunrise.png) for the skyline and light. The final gallery viewpoint combines the two engineers from the twilight board with the sunrise panorama. |

## Following the pipework

The [equipment model](process.py) and [yard](plant.py) share metre units. The main shell radius is 2.18 m and its straight section reaches 36.4 m. These dimensions were chosen for the film. The macro shot uses a separate local patch with the same radius so the camera can resolve the stud threads, throat, cladding lap and instrument fittings.

| Circuit | Visible route in Blender |
| --- | --- |
| Feed | West rack to an intermediate shell nozzle |
| Overhead | Top outlet, swept bend, supported drop outside the access rings, elevated horizontal condenser, lower reflux receiver |
| Reflux and product | Receiver outlet to the pump suction, discharge branch for distillate, pumped return to the upper shell |
| Bottom circulation | Low draw to an external vertical reboiler and a higher two-phase return |
| Access | Two alternating stair runs, staggered landings, stringers, inner and outer handrails, ring platforms and support brackets |
| Observation | Shell-mounted viewing port, pressure connection, local dial, small-bore tubing and lower level bridle |

A P&ID defines connections. The camera angles, routing in three dimensions, supports and spacing are creative choices. Equipment outside the featured unit is simplified scenery. The scene omits complete utility, vent, drain, relief and control networks. It has no stress, hydraulic, clearance or code-compliance review and is unsuitable for construction or operating decisions.

## Motion inside the port

The reference for upward vapor through a lateral liquid stream is the [AIChE sieve tray demonstration](https://www.youtube.com/watch?v=iahkOxbZ4Rk). See also the [tray flow model](https://www.sciencedirect.com/science/article/pii/S0009250999004923) and [industrial-scale measurements](https://www.sciencedirect.com/science/article/pii/S026387622100304X). The study workbook supplies no tray geometry or fluid properties.

[The animation model](fluid.py) follows 340 bubbles at different depths and sizes. It integrates buoyancy, quadratic drag and lateral slip in 12 substeps per film frame. Large bubbles flatten more than small ones. Bubbles dwell briefly against the surface and shrink as they rupture. Each release excites a damped surface wave near its point of contact. The free surface uses 36 gravity–capillary modes and a wetting lip at the front. The [linear wave relation](https://api.drum.lib.umd.edu/server/api/core/bitstreams/c10ba9a6-41fa-42ad-8eda-25e7f3e6d57d/content#page=16) sets the mode frequencies.

The animation uses illustrative values of 860 kg/m³ for liquid density and 0.030 N/m for surface tension. It represents the small volume visible through the window. It does not solve column hydraulics, material or energy balances, vapor–liquid equilibrium, coalescence or mass transfer. The motion cannot establish the cause of the yield change.

## Cross-check against the teaching case

The [English story](../../three-points/source/story.txt), [research notes](../../three-points/research/Research-notes.txt), [original results](../../three-points/research/Results.txt) and [pinned public study workbook](https://github.com/industrial-data/all-you-need-is-noise/blob/0ec78fd4aa2c0cab0c202f1211190cb835c24a40/01_supervised/distillation_tower_noise_paper.xlsx) distinguish the constructed yield from the dramatized business decisions.

| Comparison | 12 March 2017 | 9 December 2016 |
| --- | ---: | ---: |
| Temperature | 49.34 °C | 49.82 °C |
| Standard flow | 358.5 m³/h | 356.2 m³/h |
| Yield | 70.15% | 67.14% |
| Interval since previous reading | 2 days | 7 days |
| Pressure change since previous reading | −0.01% | −8.02% |

The gap is 3.01 percentage points. The gauge compresses the second change into the shot. Only the endpoints are known. With the previous reading indexed to 100.00, a drop of 8.02% gives 91.98. Seven days separate these observations. The pressure trajectory between them is unknown. A single critically damped response drives both the pointer and the numeric field. [Scene checks](check_scene.py) decode the active glyphs and compare them to the needle angle on all 402 frames of the instrument sequence.

The [reproduction script](../../three-points/research/check_case.py) was run locally with the [pinned dependencies](../../three-points/research/requirements.txt) and the [repository workbook](../../three-points/research/distillation_tower_noise_paper.xlsx). The case has 253 samples and 23 measured signals. Both 400-tree screens rank temperature and flow first. Ten signals beat the synthetic noise variable. The middle flow band in the lower-temperature branch averages 70.65%. Differencing removes the first observation, leaving 176 training and 76 test examples. The third input is the magnitude of the change in pressure in the workbook's units. The gauge uses a relative percentage for storytelling.

| Quantity | Stored results | Local rerun |
| --- | ---: | ---: |
| Synthetic noise importance | 2.12% | 2.11% |
| Two-input RMSE in yield points | 0.96234 | 0.96293 |
| Three-input RMSE in yield points | 0.62271 | 0.62272 |
| Error reduction | 35.29% | 35.33% |
| Forecast at the illustrated conditions | 70.6846% | 70.6848% |

Minor numerical differences remain between runs. The film retains the original chart values. Both runs give 35.3% lower error and a 70.7% forecast at the stated precision. The Friday trial average of 70.4%, purity, energy savings, shutdown decision and apprenticeship belong to the screenplay. The model comparison alone establishes no plant operating target.
