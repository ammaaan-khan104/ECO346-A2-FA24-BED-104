# ECO346 Assignment 2 (Fall 2026)

**Registration number:** FA24-BED-104

**Section:** A

**Focus country:** Finland (FIN)

**Other countries:** India, Botswana, Tunisia, Mongolia, Pakistan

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

**Written answer**

My 6 countries' ranks moved very little when I changed the formula (12 places in total), but they moved much more when I added women's participation (30 places in total). Pakistan fell from 116 to 128, Botswana rose from 108 to 101, and Finland stayed at 5.

This happened because the first 5 indicators are strongly correlated with each other. Whichever formula we use to average them, the order stays almost the same. Women's participation has almost zero correlation with those indicators, so it adds new information.

One caution: a rank depends on what we choose to measure. So one table cannot prove that one country is better than another in every way.

## Question 2: How the indicators move together

![Figure 2a](figures/fig2a_heatmap_spearman.svg)

![Figure 2b](figures/fig2b_profiles_small_multiples.svg)

**Least correlated indicator:** women's labor force participation (`lfp_female`), mean absolute Spearman correlation 0.04 with the other seven

**Written answer**

Women's participation is the least correlated indicator (average correlation 0.04). Adding it to the index brings in new information, but then the index no longer measures only "development".

Botswana is different from the others. Its women's participation is above the median (0.63), but its tertiary education (0.21) and internet use (0.57) are below the median.

Small multiples show the shape of each country clearly. However, they make it hard to compare two countries exactly on one indicator.

## Question 3: One country, four views

![Figure 3](figures/fig3_finland_four_views.svg)

**Base year:** 1990

**Average annual growth of GDP per capita, 1950-2022:** 2.49%

**Written answer**

The log axis is better because equal slopes on it mean equal growth rates. This makes the slowdown easy to see: growth was 3.96% in 1950-75, but only 0.10% in 2008-22.

I chose 1990 as the base year because it is the year before the slump. With this base, the index is 89 in 1993 and 151 in 2022. If the base were 2008, the index in 2022 would be only 101, and growth would look like it had stopped.

The moving average ends in 2020 because it needs 2 years of data on each side. The HP trend goes up to 2022, but it is less reliable at the end and can change when new data is added.

## Question 4: My countries among the world's trajectories

![Figure 4a](figures/fig4a_world_trajectories.svg)

![Figure 4b](figures/fig4b_event_time_doubling.svg)

![Figure 4c](figures/fig4c_sigma_convergence.svg)

**Doubling year of Finland:** 1969

**Standard deviation of log GDP per capita, six countries:** 0.93 in 1950, 0.69 in 2022 (sample standard deviation, n - 1)

**Written answer**

My 6 countries converged (SD fell from 0.93 to 0.69), while the world diverged (SD rose from 0.94 to 1.27).

Figure 4b sets all countries equal at their doubling year, so it shows how fast each one grew after doubling. 25 years later, Botswana was at about 600, while all the others were below 300. Figure 4a hides this.

One caution: 6 countries is a very small sample. Without Finland, the SD only falls from 0.49 to 0.43, so the result depends mostly on one country.
