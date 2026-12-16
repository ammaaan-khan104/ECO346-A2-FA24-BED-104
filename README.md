# ECO346 Assignment 2 (Fall 2026)

**Registration number:** FA24-BED-104  **Section:** A
**Focus country:** Finland (FIN). **Other countries:** India, Botswana, Tunisia, Mongolia, Pakistan

**How to run (Python):** `pip install -r requirements.txt`, then `python code/assignment2.py`.
The script reads the data directly from the course repository, checks the sample sizes (137 and 141 countries), prints every reported number, and saves the figures as SVG in `figures/`.

## Question 1: Ranking the world three ways

![Figure 1](figures/fig1_slopegraph_ranks.svg)

| Country | I1 | I2 | I3 |
|---|---|---|---|
| **Finland (focus)** | **5** | **5** | **5** |
| India | 103 | 98 | 107 |
| Botswana | 108 | 109 | 101 |
| Tunisia | 89 | 89 | 96 |
| Mongolia | 65 | 60 | 65 |
| Pakistan | 116 | 117 | 128 |

[WRITE YOUR ANSWER 1 HERE - about 120 words]

## Question 2: How the indicators move together

![Figure 2a](figures/fig2a_heatmap_spearman.svg)

![Figure 2b](figures/fig2b_profiles_small_multiples.svg)

**Least correlated indicator:** women's labor force participation (`lfp_female`), mean absolute Spearman correlation 0.04 with the other seven

[WRITE YOUR ANSWER 2 HERE - about 120 words]

## Question 3: One country, four views

![Figure 3](figures/fig3_finland_four_views.svg)

**Base year:** 1990
**Average annual growth of GDP per capita, 1950-2022:** 2.49%

[WRITE YOUR ANSWER 3 HERE - about 150 words]

## Question 4: My countries among the world's trajectories

![Figure 4a](figures/fig4a_world_trajectories.svg)

![Figure 4b](figures/fig4b_event_time_doubling.svg)

![Figure 4c](figures/fig4c_sigma_convergence.svg)

**Doubling year of Finland:** 1969
**Standard deviation of log GDP per capita, six countries:** 0.93 in 1950, 0.69 in 2022 (sample standard deviation, n - 1)

[WRITE YOUR ANSWER 4 HERE - about 150 words]
