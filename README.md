# Off-peak missed most of the greenest hours on 70% of days in the year to November 2026

*A test on open GB grid data*

Off-peak tariffs make electricity cheaper in a fixed block of night-time hours. If the day’s greenest and cheapest hours move from day to day, a fixed block cannot follow them, while a device scheduled day by day can. That raises two questions. How often does the off-peak window catch those hours? And does choosing the cheapest hours also bring lower carbon?

I tested both on three years of half-hourly GB data, from December 2023 to November 2026, comparing an off-peak window, 00:30 to 05:30, with each day’s five greenest and five cheapest hours. In the main year most of the greenest hours fell outside the window from March to October, usually around midday, while in December, January, February and November the window still held 51% to 63% of them. Measured against that window, the five cheapest hours were 23% cheaper over the year and kept 65% of the carbon saving, though in those months they were no greener than the window.

- **28%** of the day’s ten greenest half-hours fell inside 00:30 to 05:30 on an average day
- **29%** lower carbon intensity on average in the day’s five greenest hours than in the off-peak window, a gap of 34 gCO₂/kWh
- **65%** of that saving kept by choosing the five cheapest hours instead, though in December, January, February and November they were no greener than the window

The main year, 1 December 2025 to 30 November 2026, 365 days. The off-peak window is ten of the day’s 48 half-hours. “Five hours” means the ten half-hours of a day with the lowest carbon intensity, or the lowest price. Both are picked with hindsight, so each saving is the most a perfectly informed schedule could get. Ranked on NESO’s own forecast instead, the greenest hours still kept 91% of the carbon saving.

## When the greenest hours fall

### From March to October, more of the greenest hours fell around midday than in the off-peak window

Taken together, in those months the half-hours most often among the day’s ten greenest ran from 10:30 to 15:30, and from April to August that held in every single month. In December, January, February and November the window did better, but it still held only 51% to 63% of the greenest hours on an average day, so even in winter off-peak is a fair approximation rather than a match.

The cheapest hours moved the same way, a little less sharply: over the year 33% of them fell inside the window, against 28% of the greenest.

![Two heatmaps, month by half-hour of the day, showing how often each half-hour was among the day’s ten greenest and among its ten cheapest, with the off-peak window outlined](charts/fig1-heatmap.svg)

**Fig. 1.** Each cell is the share of days in that month on which that half-hour was among the day’s ten greenest (or cheapest). The outlined columns are the off-peak window, 00:30 to 05:30. UK local time, December 2025 to November 2026.

<details>
<summary>Show the numbers</summary>

**Greenest**

| Start | Dec | Jan | Feb | Mar | Apr | May | Jun | Jul | Aug | Sep | Oct | Nov |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 00:00 | 45% | 35% | 43% | 29% | 10% | 10% | 10% | 6% | 6% | 20% | 29% | 37% |
| 00:30 | 52% | 48% | 54% | 29% | 7% | 6% | 10% | 3% | 6% | 23% | 29% | 40% |
| 01:00 | 52% | 61% | 61% | 30% | 7% | 10% | 10% | 3% | 6% | 23% | 26% | 50% |
| 01:30 | 55% | 68% | 61% | 37% | 7% | 6% | 7% | 0% | 6% | 23% | 29% | 47% |
| 02:00 | 71% | 68% | 64% | 39% | 10% | 10% | 7% | 3% | 6% | 20% | 32% | 57% |
| 02:30 | 65% | 65% | 71% | 42% | 7% | 10% | 3% | 0% | 6% | 23% | 32% | 53% |
| 03:00 | 65% | 77% | 68% | 45% | 7% | 16% | 3% | 0% | 10% | 20% | 29% | 63% |
| 03:30 | 74% | 65% | 71% | 35% | 3% | 10% | 3% | 3% | 10% | 17% | 29% | 57% |
| 04:00 | 65% | 68% | 75% | 39% | 3% | 10% | 3% | 0% | 10% | 17% | 35% | 67% |
| 04:30 | 58% | 48% | 71% | 35% | 3% | 10% | 3% | 0% | 10% | 13% | 23% | 53% |
| 05:00 | 39% | 26% | 36% | 13% | 0% | 3% | 0% | 0% | 3% | 0% | 16% | 27% |
| 05:30 | 16% | 13% | 14% | 3% | 0% | 6% | 0% | 0% | 0% | 0% | 6% | 13% |
| 06:00 | 16% | 6% | 11% | 6% | 0% | 3% | 0% | 0% | 0% | 0% | 3% | 7% |
| 06:30 | 6% | 6% | 7% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 3% | 3% |
| 07:00 | 3% | 0% | 0% | 3% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 3% |
| 07:30 | 3% | 0% | 0% | 0% | 3% | 0% | 0% | 0% | 0% | 0% | 0% | 3% |
| 08:00 | 3% | 0% | 0% | 3% | 3% | 0% | 0% | 3% | 0% | 0% | 0% | 3% |
| 08:30 | 3% | 3% | 0% | 6% | 3% | 0% | 3% | 3% | 0% | 0% | 3% | 0% |
| 09:00 | 0% | 0% | 0% | 16% | 10% | 13% | 7% | 6% | 0% | 3% | 10% | 3% |
| 09:30 | 0% | 3% | 0% | 19% | 7% | 29% | 17% | 6% | 6% | 17% | 19% | 13% |
| 10:00 | 3% | 0% | 4% | 32% | 27% | 42% | 40% | 42% | 48% | 43% | 39% | 13% |
| 10:30 | 3% | 6% | 4% | 35% | 47% | 65% | 53% | 58% | 58% | 53% | 52% | 17% |
| 11:00 | 0% | 6% | 4% | 42% | 67% | 81% | 73% | 74% | 74% | 63% | 65% | 23% |
| 11:30 | 6% | 6% | 4% | 48% | 73% | 77% | 73% | 90% | 87% | 70% | 61% | 27% |
| 12:00 | 3% | 6% | 4% | 52% | 83% | 84% | 87% | 94% | 90% | 73% | 68% | 30% |
| 12:30 | 6% | 3% | 7% | 48% | 90% | 81% | 93% | 97% | 94% | 80% | 61% | 27% |
| 13:00 | 0% | 0% | 7% | 45% | 93% | 77% | 93% | 94% | 94% | 87% | 65% | 20% |
| 13:30 | 0% | 0% | 4% | 39% | 87% | 87% | 97% | 97% | 87% | 77% | 45% | 17% |
| 14:00 | 0% | 0% | 7% | 29% | 80% | 84% | 93% | 100% | 84% | 70% | 32% | 7% |
| 14:30 | 0% | 0% | 4% | 26% | 70% | 68% | 80% | 87% | 84% | 53% | 23% | 0% |
| 15:00 | 0% | 0% | 0% | 6% | 70% | 48% | 60% | 52% | 55% | 30% | 13% | 0% |
| 15:30 | 0% | 0% | 0% | 3% | 37% | 29% | 27% | 32% | 29% | 20% | 3% | 0% |
| 16:00 | 0% | 0% | 0% | 0% | 27% | 0% | 13% | 19% | 10% | 10% | 0% | 0% |
| 16:30 | 0% | 0% | 0% | 0% | 10% | 0% | 7% | 10% | 3% | 0% | 3% | 0% |
| 17:00 | 0% | 0% | 0% | 0% | 0% | 0% | 3% | 6% | 3% | 3% | 0% | 0% |
| 17:30 | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| 18:00 | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| 18:30 | 0% | 0% | 4% | 3% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| 19:00 | 10% | 6% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| 19:30 | 13% | 6% | 7% | 3% | 0% | 0% | 0% | 0% | 0% | 0% | 3% | 0% |
| 20:00 | 13% | 10% | 7% | 3% | 0% | 0% | 0% | 0% | 0% | 0% | 3% | 3% |
| 20:30 | 16% | 19% | 11% | 6% | 3% | 0% | 0% | 0% | 0% | 0% | 6% | 3% |
| 21:00 | 29% | 29% | 14% | 13% | 3% | 0% | 0% | 0% | 0% | 0% | 6% | 17% |
| 21:30 | 39% | 35% | 25% | 16% | 3% | 3% | 0% | 0% | 0% | 3% | 10% | 23% |
| 22:00 | 39% | 48% | 32% | 23% | 3% | 3% | 3% | 0% | 0% | 7% | 19% | 37% |
| 22:30 | 35% | 52% | 43% | 29% | 10% | 6% | 3% | 3% | 0% | 10% | 23% | 40% |
| 23:00 | 45% | 52% | 54% | 32% | 13% | 6% | 7% | 3% | 10% | 13% | 26% | 47% |
| 23:30 | 48% | 52% | 50% | 35% | 13% | 6% | 7% | 3% | 3% | 13% | 19% | 50% |

**Cheapest**

| Start | Dec | Jan | Feb | Mar | Apr | May | Jun | Jul | Aug | Sep | Oct | Nov |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 00:00 | 48% | 55% | 36% | 35% | 10% | 6% | 7% | 6% | 6% | 20% | 29% | 33% |
| 00:30 | 29% | 35% | 7% | 29% | 17% | 10% | 7% | 6% | 6% | 23% | 26% | 23% |
| 01:00 | 45% | 42% | 21% | 27% | 30% | 16% | 13% | 10% | 10% | 23% | 39% | 37% |
| 01:30 | 65% | 48% | 36% | 30% | 23% | 16% | 13% | 10% | 10% | 23% | 45% | 50% |
| 02:00 | 61% | 55% | 43% | 35% | 23% | 23% | 10% | 13% | 16% | 27% | 52% | 60% |
| 02:30 | 68% | 68% | 46% | 32% | 17% | 19% | 13% | 16% | 19% | 23% | 35% | 70% |
| 03:00 | 65% | 61% | 54% | 45% | 33% | 23% | 27% | 10% | 19% | 13% | 45% | 70% |
| 03:30 | 71% | 71% | 68% | 45% | 33% | 32% | 27% | 19% | 23% | 27% | 29% | 80% |
| 04:00 | 71% | 68% | 68% | 48% | 27% | 26% | 20% | 10% | 16% | 20% | 35% | 80% |
| 04:30 | 84% | 65% | 75% | 42% | 23% | 26% | 17% | 13% | 16% | 20% | 42% | 83% |
| 05:00 | 52% | 32% | 54% | 13% | 13% | 19% | 7% | 3% | 6% | 7% | 23% | 47% |
| 05:30 | 58% | 45% | 50% | 6% | 7% | 16% | 7% | 3% | 6% | 3% | 19% | 57% |
| 06:00 | 16% | 10% | 36% | 10% | 3% | 10% | 3% | 10% | 6% | 3% | 6% | 17% |
| 06:30 | 19% | 10% | 29% | 6% | 0% | 6% | 3% | 6% | 6% | 3% | 0% | 10% |
| 07:00 | 3% | 10% | 11% | 3% | 0% | 10% | 7% | 6% | 13% | 3% | 0% | 13% |
| 07:30 | 3% | 0% | 7% | 3% | 0% | 0% | 3% | 6% | 0% | 3% | 0% | 7% |
| 08:00 | 6% | 3% | 14% | 3% | 0% | 3% | 3% | 16% | 6% | 0% | 0% | 13% |
| 08:30 | 0% | 3% | 4% | 0% | 3% | 3% | 3% | 13% | 3% | 0% | 0% | 3% |
| 09:00 | 0% | 6% | 0% | 13% | 3% | 6% | 17% | 6% | 19% | 13% | 0% | 7% |
| 09:30 | 3% | 3% | 0% | 19% | 10% | 23% | 17% | 23% | 19% | 13% | 10% | 7% |
| 10:00 | 3% | 10% | 11% | 19% | 17% | 19% | 27% | 32% | 29% | 37% | 26% | 10% |
| 10:30 | 0% | 13% | 14% | 23% | 27% | 29% | 33% | 29% | 45% | 37% | 26% | 13% |
| 11:00 | 6% | 19% | 25% | 29% | 50% | 52% | 53% | 55% | 61% | 53% | 39% | 13% |
| 11:30 | 6% | 13% | 18% | 32% | 47% | 58% | 60% | 55% | 61% | 57% | 52% | 17% |
| 12:00 | 6% | 23% | 21% | 29% | 57% | 61% | 67% | 71% | 68% | 63% | 48% | 23% |
| 12:30 | 16% | 19% | 11% | 39% | 53% | 55% | 77% | 68% | 74% | 63% | 52% | 13% |
| 13:00 | 16% | 16% | 14% | 45% | 60% | 71% | 83% | 77% | 65% | 77% | 42% | 13% |
| 13:30 | 10% | 13% | 21% | 48% | 73% | 71% | 77% | 74% | 74% | 77% | 45% | 7% |
| 14:00 | 3% | 0% | 18% | 45% | 70% | 74% | 70% | 74% | 71% | 63% | 35% | 3% |
| 14:30 | 3% | 6% | 14% | 45% | 53% | 65% | 70% | 65% | 61% | 67% | 39% | 0% |
| 15:00 | 0% | 0% | 4% | 23% | 43% | 52% | 50% | 48% | 35% | 33% | 16% | 0% |
| 15:30 | 0% | 0% | 4% | 23% | 43% | 39% | 43% | 42% | 32% | 30% | 13% | 0% |
| 16:00 | 0% | 0% | 7% | 6% | 23% | 19% | 20% | 42% | 19% | 13% | 6% | 0% |
| 16:30 | 0% | 0% | 4% | 3% | 17% | 6% | 20% | 32% | 29% | 10% | 3% | 0% |
| 17:00 | 0% | 0% | 0% | 0% | 7% | 3% | 7% | 10% | 6% | 0% | 0% | 0% |
| 17:30 | 0% | 0% | 0% | 0% | 0% | 10% | 7% | 10% | 0% | 0% | 0% | 0% |
| 18:00 | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| 18:30 | 0% | 0% | 4% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| 19:00 | 0% | 0% | 4% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| 19:30 | 0% | 3% | 4% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 3% |
| 20:00 | 3% | 3% | 4% | 3% | 0% | 0% | 0% | 0% | 0% | 0% | 3% | 0% |
| 20:30 | 3% | 3% | 7% | 3% | 0% | 0% | 0% | 0% | 0% | 0% | 6% | 0% |
| 21:00 | 10% | 6% | 7% | 3% | 3% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| 21:30 | 13% | 13% | 11% | 13% | 7% | 0% | 0% | 0% | 0% | 0% | 6% | 7% |
| 22:00 | 19% | 13% | 11% | 13% | 7% | 0% | 0% | 0% | 0% | 0% | 16% | 17% |
| 22:30 | 26% | 32% | 29% | 29% | 10% | 0% | 3% | 3% | 3% | 10% | 23% | 20% |
| 23:00 | 42% | 52% | 36% | 42% | 27% | 10% | 3% | 3% | 16% | 17% | 32% | 33% |
| 23:30 | 45% | 52% | 43% | 39% | 30% | 13% | 7% | 3% | 19% | 23% | 35% | 40% |

</details>

## Is it the same every year?

### The pattern held in all three years, and the share of days rose from 56% to 70%

The share of days on which most of the greenest hours fell outside off-peak was 56% in the first year, 63% in the second and 70% in the main year. Part of the latest rise comes from dirtier nights rather than only greener middays: in June 2026 the off-peak window averaged 149.2 gCO₂/kWh against 93.4 in June 2025.

In every year, March to August had most of the greenest hours outside the window. Winter was less settled: in December 2023 the window held only 36% of them.

![Line chart by month for the three years: the share of the day’s ten greenest half-hours that fell inside the off-peak window](charts/fig2-years.svg)

**Fig. 2.** Share of each day’s ten greenest half-hours that fell inside 00:30 to 05:30, averaged by month. Above 50%, most of the greenest hours were inside off-peak on an average day.

<details>
<summary>Show the numbers</summary>

| Month | December 2025 to November 2026 | December 2024 to November 2025 | December 2023 to November 2024 |
|:--|--:|--:|--:|
| Dec | 59% | 49% | 36% |
| Jan | 59% | 62% | 52% |
| Feb | 63% | 49% | 48% |
| Mar | 34% | 25% | 37% |
| Apr | 5% | 13% | 22% |
| May | 9% | 15% | 23% |
| Jun | 5% | 20% | 24% |
| Jul | 1% | 16% | 31% |
| Aug | 7% | 13% | 10% |
| Sep | 18% | 20% | 50% |
| Oct | 28% | 47% | 59% |
| Nov | 51% | 55% | 67% |

</details>

## A fixed window or day-by-day timing?

### A fixed midday window got most of the summer saving, but in winter no fixed window did much better than off-peak

A fairer test of whether the best hours really move from day to day compares day-by-day timing with the best fixed window, not only with off-peak. For each month I took the five-hour window, at a fixed clock time, with the lowest average carbon intensity, chosen with hindsight like everything here. From May to August that window started at 10:30 and got 92% to 97% of the saving that each day’s five greenest hours got, so in summer a fixed midday window would have done almost as well.

In December, January, February and November the best fixed window was an overnight one, at most 1.2 gCO₂/kWh cleaner than off-peak, while each day’s greenest hours beat the window by 12.6 to 17.2, and on 29% to 43% of days most of them fell outside it. That is where the best hours move from day to day, and only day-by-day timing beat the window there. In March, April, September and October a fixed window got 33%, 87%, 75% and 46% of the saving respectively.

Over the whole year, the best single fixed window, starting at 10:00, got 37% of the saving, and a fixed window chosen for each season got 68%.

| Month | Off-peak window | Best fixed window starts | Best fixed window | Each day’s five greenest hours | Share of the day-by-day saving got by the fixed window |
|:--|--:|--:|--:|--:|--:|
| December 2025 | 89.0 | 00:00 | 88.3 | 75.5 | not shown |
| January 2026 | 114.3 | 00:00 | 113.1 | 97.0 | not shown |
| February 2026 | 103.7 | 00:30 | 103.7 | 91.0 | not shown |
| March 2026 | 104.2 | 10:00 | 96.3 | 80.2 | 33% |
| April 2026 | 95.9 | 11:00 | 64.5 | 59.7 | 87% |
| May 2026 | 125.2 | 10:30 | 85.3 | 81.7 | 92% |
| June 2026 | 149.2 | 10:30 | 90.3 | 88.1 | 96% |
| July 2026 | 139.6 | 10:30 | 78.4 | 76.7 | 97% |
| August 2026 | 137.1 | 10:30 | 80.1 | 76.5 | 94% |
| September 2026 | 102.4 | 10:00 | 77.0 | 68.3 | 75% |
| October 2026 | 103.7 | 09:30 | 92.3 | 79.0 | 46% |
| November 2026 | 150.3 | 00:30 | 150.3 | 137.7 | not shown |
| Year | 117.9 | 10:00 | 105.5 | 84.2 | 37% |

**Table 1.** Average carbon intensity in gCO₂/kWh by month of the main year. The best fixed window is the five-hour block at a fixed clock time with the lowest monthly average, chosen with hindsight. Windows do not run past midnight, so an overnight block shows as starting at 00:00. The share is not shown where the day-by-day saving is under 20 gCO₂/kWh.

## Do the cheapest hours bring lower carbon?

### Measured against off-peak, timing by price kept 65% of the carbon saving, but not in winter

The baseline here is the off-peak window, not unmanaged demand, so this asks how much price timing adds on top of a fixed off-peak tariff. On price, the five cheapest hours were £23.2/MWh cheaper than the window on average over the year, 23% less. Against that window, the five greenest hours of each day were 33.7 gCO₂/kWh cleaner on average and the five cheapest hours 21.8 cleaner, so choosing by price alone kept 65% of the carbon saving. The year before, the share was 55%. In the first year the whole saving was only 19.3 gCO₂/kWh, too small for a stable share, and the cheapest hours were 6.5 cleaner than the window.

Within each day, price and carbon intensity moved together, with a rank correlation of 0.69 on average over the year and between 0.61 and 0.77 in every month, winter included. Price timing did best from April to September, when it kept between 67% and 86% of the saving, and worst in winter. In December, January, February and November the cheapest hours were no greener than the window, ranging on average from 3.1 gCO₂/kWh dirtier to 0.4 cleaner, while the greenest hours beat it by 12.6 to 17.2, against 62.9 in July. In those four months the window already held 47% to 61% of the cheapest hours on an average day, and the five cheapest hours were only 3% to 9% cheaper than it, against 23% over the year. Because the summer months carry most of the saving, the yearly figure leans on them.

The same holds overnight. For a car plugged in only from 18:00 to 08:00, the ten cheapest half-hours of that window averaged 117.8 gCO₂/kWh, against 117.9 for off-peak, while the ten greenest averaged 111.0.

![Bar chart by month: how far below the off-peak window the carbon intensity of the five greenest and of the five cheapest hours was](charts/fig3-price.svg)

**Fig. 3.** Average carbon intensity of the off-peak window minus that of each day’s five greenest hours and of its five cheapest hours, by month, in gCO₂/kWh. Below zero, the cheapest hours were dirtier than off-peak. The share kept by price is shown only where the greenest hours beat the window by at least 20 gCO₂/kWh, because below that it swings with small differences.

<details>
<summary>Show the numbers</summary>

| Month | Greenest five hours, gCO₂/kWh below off-peak | Cheapest five hours, gCO₂/kWh below off-peak | Share of the saving kept by price |
|:--|--:|--:|--:|
| December 2025 | 13.5 | −2.3 | not shown |
| January 2026 | 17.2 | −0.7 | not shown |
| February 2026 | 12.7 | 0.4 | not shown |
| March 2026 | 24.0 | 12.1 | 50% |
| April 2026 | 36.1 | 24.2 | 67% |
| May 2026 | 43.5 | 35.1 | 81% |
| June 2026 | 61.1 | 52.4 | 86% |
| July 2026 | 62.9 | 52.5 | 84% |
| August 2026 | 60.6 | 49.6 | 82% |
| September 2026 | 34.1 | 25.4 | 74% |
| October 2026 | 24.7 | 14.0 | 57% |
| November 2026 | 12.6 | −3.1 | not shown |
| Year | 33.7 | 21.8 | 65% |

</details>

## One day at a time

### 21 June 2026, half-hour by half-hour

Here is one day of the main year, 21 June 2026, chosen for illustration. The top chart is carbon intensity and the bottom one is price, on the same half-hours, with the off-peak window shaded. Dots mark the day’s ten greenest half-hours on the top chart and its ten cheapest on the bottom one.

Sunday 21 June 2026: 0 of the ten greenest and 0 of the ten cheapest half-hours fell in the off-peak window.

![Carbon intensity and price on 21 June 2026, half-hour by half-hour, with the off-peak window shaded and the ten greenest and ten cheapest half-hours marked](charts/fig4-day.svg)

**Fig. 4.** Carbon intensity in gCO₂/kWh and wholesale price in £/MWh, UK local time.

<details>
<summary>Show the numbers for this day</summary>

| Start | gCO₂/kWh | £/MWh | Off-peak | Greenest | Cheapest |
|:--|--:|--:|:-:|:-:|:-:|
| 00:00 | 206 | 120.75 |  |  |  |
| 00:30 | 203 | 117.32 | yes |  |  |
| 01:00 | 201 | 110.74 | yes |  |  |
| 01:30 | 202 | 110.20 | yes |  |  |
| 02:00 | 199 | 111.01 | yes |  |  |
| 02:30 | 190 | 112.47 | yes |  |  |
| 03:00 | 185 | 113.97 | yes |  |  |
| 03:30 | 184 | 115.54 | yes |  |  |
| 04:00 | 181 | 116.67 | yes |  |  |
| 04:30 | 175 | 111.70 | yes |  |  |
| 05:00 | 176 | 112.16 | yes |  |  |
| 05:30 | 165 | 111.32 |  |  |  |
| 06:00 | 154 | 103.25 |  |  |  |
| 06:30 | 151 | 107.11 |  |  |  |
| 07:00 | 141 | 95.15 |  |  |  |
| 07:30 | 131 | 99.77 |  |  |  |
| 08:00 | 124 | 95.71 |  |  |  |
| 08:30 | 114 | 95.21 |  |  |  |
| 09:00 | 104 | 94.82 |  |  |  |
| 09:30 | 100 | 92.27 |  |  |  |
| 10:00 | 98 | 92.59 |  | yes |  |
| 10:30 | 96 | 91.51 |  | yes | yes |
| 11:00 | 95 | 91.14 |  | yes | yes |
| 11:30 | 94 | 92.80 |  | yes |  |
| 12:00 | 96 | 92.50 |  | yes |  |
| 12:30 | 95 | 93.29 |  | yes |  |
| 13:00 | 90 | 92.20 |  | yes | yes |
| 13:30 | 89 | 90.92 |  | yes | yes |
| 14:00 | 92 | 90.12 |  | yes | yes |
| 14:30 | 91 | 91.67 |  | yes | yes |
| 15:00 | 101 | 89.60 |  |  | yes |
| 15:30 | 108 | 88.43 |  |  | yes |
| 16:00 | 124 | 85.11 |  |  | yes |
| 16:30 | 139 | 86.97 |  |  | yes |
| 17:00 | 155 | 101.98 |  |  |  |
| 17:30 | 168 | 95.54 |  |  |  |
| 18:00 | 172 | 100.62 |  |  |  |
| 18:30 | 177 | 117.96 |  |  |  |
| 19:00 | 181 | 122.99 |  |  |  |
| 19:30 | 190 | 125.29 |  |  |  |
| 20:00 | 195 | 132.57 |  |  |  |
| 20:30 | 195 | 127.84 |  |  |  |
| 21:00 | 196 | 131.35 |  |  |  |
| 21:30 | 195 | 135.84 |  |  |  |
| 22:00 | 191 | 125.49 |  |  |  |
| 22:30 | 196 | 121.68 |  |  |  |
| 23:00 | 192 | 114.36 |  |  |  |
| 23:30 | 191 | 114.95 |  |  |  |

</details>

Every day of the main year is in `results/daily_y3.json`, half-hour by half-hour, and its daily figures are in `results/daily_metrics_y3.csv`.

## Limits

### What this does not show

- **Average, not marginal.** Every carbon figure is the average intensity of the GB mix in each half-hour. Shifting demand changes what the marginal plant does, and in GB that is usually gas, so the carbon benefit of shifting is likely concentrated in the low and negative price hours, when clean output would otherwise be turned down. None of these figures is a measure of avoided emissions.
- **Hindsight.** The greenest and cheapest hours are picked after the fact, so every saving here is the most a perfectly informed schedule could get. Ranking each day’s half-hours on NESO’s forecast instead, and scoring them on the actual values, kept 91% of the carbon saving over the year. That forecast is NESO’s latest, not a day-ahead one, so even this is generous. The best fixed windows are chosen with hindsight too.
- **Wholesale energy price only.** Prices are Elexon’s Market Index Data (APXMIDP), an index of short-term trades in each half-hour. It is not the day-ahead auction and not a retail tariff, and it leaves out network charges, levies and the flexibility revenues an aggregator can earn.
- **One device, not a fleet.** Every figure treats one small load that cannot move the market. A large fleet shifting into the same half-hours would raise their price and could change their carbon intensity.
- **National, not regional.** These are national figures. Carbon intensity varies a lot by region, and so would the best hours.
- **Midday needs a device that is there at midday.** A home battery can use the midday hours, but a car parked at work often cannot, and a heat pump only in part. The ten half-hours also need not be consecutive. For a car plugged in from 18:00 to 08:00 the fair test is the overnight window: there the ten greenest half-hours were only 6.9 gCO₂/kWh (6%) cleaner than off-peak, and 58% of them fell inside it on an average day.
- **One window.** The window tested is 00:30 to 05:30 all year. Real off-peak tariffs use other hours, which differ by supplier, region and meter.
- **Gaps.** A few half-hours are missing or have no traded volume, as listed under Method. One carbon value, on 6 August 2026 at 12:00 UK time, reads 0 gCO₂/kWh, which is a feed glitch. I kept it as published and do not quote it.

## Method and sources

### How I built and checked this

**Data.** Carbon intensity is the national half-hourly “actual” series from the NESO Carbon Intensity API (52,577 half-hours). Price is Elexon’s Market Index Data from the APXMIDP provider, in £/MWh (52,606 half-hours, of which 23 with no traded volume are treated as missing).

**Range.** 1 December 2023 to 30 November 2026, 1,096 days in UK local time, split into three years that run from December to November. The main year is December 2025 to November 2026.

**Definitions.** The off-peak window is the half-hours starting from 00:30 up to 05:30. A day’s “five greenest hours” are its ten half-hours with the lowest carbon intensity, and its “five cheapest hours” the ten with the lowest price, ties going to the earlier half-hour. A fixed window is any five-hour block starting on the half-hour from 00:00 to 19:00. A day counts only with at least 40 half-hours of data and at least 8 in the off-peak window. The overnight comparison needs at least 24 of its 28 half-hours, and every saving compares averages over the same days.

**Gaps.** The carbon feed is missing 31 half-hours in one stretch, which a second query confirmed are missing at source, so 12 June 2024 is left out of the carbon figures. The price feed is missing 2 half-hours. No day is left out of the price figures. The overnight comparison, which needs the evening before, also leaves out 1 December 2023 and, for price, 29 June 2025 and 27 July 2026. Nothing was filled in.

**Checks.** Three independent scripts, written without seeing the analysis code, recomputed 497 figures between them and matched every one, and six half-hours re-fetched from the live APIs matched the stored data. The scripts and their results are in `checks/`.

**How it was built.** I built this analysis by directing AI agents. Every number here is generated by a script from the analysis output, not typed by hand.

**Data and code.** Everything behind these figures is in this repository, listed under [What is in this repository](#what-is-in-this-repository). Run from its folder, `python3 analysis/analysis.py` rebuilds every figure from the two inputs in `data/`. These files are a copy for checking the analysis, not a replacement for the NESO and Elexon sources.

**Sources**

- **Carbon intensity.** Carbon intensity data: National Energy System Operator (NESO) Carbon Intensity API, [carbonintensity.org.uk](https://carbonintensity.org.uk), licensed [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Half-hourly values aggregated and analysed by the author. NESO has not endorsed this analysis.
- **Price.** Market Index Data (APXMIDP) as published by Elexon. Contains BMRS data © Elexon Limited copyright and database right 2026. Used under the [licence to use BMRS data](https://www.elexon.co.uk/bsc/data/balancing-mechanism-reporting-agent/copyright-licence-bmrs-data/). Elexon does not endorse this analysis.
- **The questions.** Both questions come from public posts on LinkedIn by Axle Energy’s co-founders, on [3 July](https://www.linkedin.com/feed/update/urn:li:activity:7478840164631474178/) and [7 July 2026](https://www.linkedin.com/feed/update/urn:li:activity:7480142363278057472/).
- **Independence.** This is an independent analysis. It is not endorsed by NESO, Elexon or Axle Energy.

## What is in this repository

| Folder | What it holds |
|:--|:--|
| `analysis/` | `analysis.py`, which builds every figure from the two inputs, and `test_analysis.py`, which tests it on small synthetic days |
| `data/` | the half-hourly data, notes on its gaps and the data licences |
| `scripts/` | the scripts that fetched the data from the NESO and Elexon APIs and tidied it |
| `checks/` | the three independent recomputes and their comparisons with the results, plus the live spot check |
| `results/` | the analysis output, with every key explained in `results/README.md` |
| `charts/` | `make_charts.py`, which draws the four charts above from `results/` |

To rebuild everything with Python 3.11 or later:

```bash
pip install -r requirements.txt
python3 analysis/analysis.py
python3 analysis/test_analysis.py
python3 checks/recompute.py
python3 checks/recompute_fixed.py && python3 checks/compare_fixed.py
python3 checks/recompute_price.py
python3 charts/make_charts.py
```

Noemi Ferrarese · [noemi.web.app](https://noemi.web.app)
