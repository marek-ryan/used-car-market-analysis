# Used Car Market Analysis

How hybrid sales differ from petrol across 6,738 UK used Toyota listings, and how long a hybrid takes to pay back its price premium. At 12,000 miles a year that takes 21 years on fleet averages, but 3.7 years for a Yaris hybrid against a Yaris petrol.

![Fuel type share by price band](images/fuel_mix_by_price.png)

## The brief

A UK used-car dealer wants to sell more hybrid and electric cars ahead of new cars having to be zero emission from 2030. It sold no electric cars in the last year, so hybrids stand in for them. The brief asks two questions: how hybrid sales differ from the other fuel types, and what would make hybrids more appealing.

I built this as the practical case study in a data science course, then went back and added hypothesis tests, a running-cost model and depreciation fits. The brief and the dataset come from the course.

## Findings

6,520 listings after cleaning: petrol 60.4%, hybrid 31.0%, diesel 7.1%, other 1.6%.

| | Hybrid | Petrol |
|---|---|---|
| Listings | 2,020 | 3,938 |
| Mean price | £17,292 | £9,975 |
| Median price | £16,535 | £9,250 |
| Mean mpg | 75.3 | 58.3 |
| Mean road tax | £61 | £104 |
| Mean mileage | 23,957 | 18,160 |

- Hybrids list 73% higher on average, claim 29% better mpg and pay 42% less road tax.
- All four differences are significant on Mann-Whitney U (p < 0.001). At this sample size that is expected, so the size of the gap is the useful part.
- Hybrid share climbs with price: 4% up to £10k, 38% at £10k to £15k, 60% at £15k to £20k, 76% over £20k.
- The cheap end is mostly Aygo, which has no hybrid version: 1,768 of the 2,812 listings up to £10k are Aygos. The 117 hybrids in that band are older Yaris (89), Auris (26) and Prius (2), median registration 2014.
- Yaris is the most listed model (2,061) but only 27% hybrid. C-HR, Auris, Corolla and RAV4 run 51% to 74% hybrid, Prius 92%.

![Top 10 models by fuel type](images/model_mix.png)

![Price and mpg distributions, hybrid vs petrol](images/hybrid_vs_petrol.png)

### Does a hybrid pay for itself?

![Miles to break even, hybrid vs petrol](images/breakeven.png)

- On fleet averages, no. The £7,316 premium takes 251,644 miles of fuel and tax savings to recover, 21 years at 12,000 miles a year. At £2.00/l petrol it is still 188,951 miles.
- That result is mostly model mix. Almost half the petrol listings (1,865 of 3,938) are Aygos at £7,938 on average, with no hybrid version to compare against.
- Within the same model the premium is £1,894 to £5,153. Yaris pays back in 44,932 miles (3.7 years) and Corolla in 63,744 (5.3 years), while RAV4 is slowest at 106,832.
- Same model is not the same car. The Yaris hybrids here are older (mean registration 2016.4 vs 2017.2) and have more miles (23,731 vs 18,347), so a true like-for-like Yaris premium is probably above £1,894. RAV4 and Corolla have only 51 and 74 petrol listings.
- The cost model uses manufacturer mpg and ignores resale value, insurance and servicing, so read these as a rough guide.
- 11 listings have impossible mpg (2.8 to 6.0): 10 Hilux diesels and one C-HR petrol. They are kept. Dropping them moves C-HR payback from 80,694 to 82,130 miles.

### Depreciation

Linear fit of price on mileage.

- Per 10,000 miles, hybrids lose £1,621, petrol £1,152 and diesel £2,668.
- Hybrids start higher (fitted zero-mile price £21,176 vs £12,068), so as a share of that they lose less: 7.7% vs 9.5%, diesel 10.0%.
- Within model, in pounds, it is mixed. Yaris (£915 hybrid vs £1,232 petrol) and Auris (£823 vs £935) favor the hybrid, while C-HR (£1,655 vs £1,446) and RAV4 (£1,994 vs £1,673) don't. Corolla is left out because its petrol fit is flat (R-squared 0.00, 74 listings).
- The fits use mileage only, with no age term, and R-squared runs 0.15 to 0.35 across fuel types, so treat them as rough.

### Other checks

- Hybrid share by registration year moves between 24% and 39% from 2013 to 2020 with no trend. `year` is the registration year and the brief describes the rows as cars sold over one six-month window, so this says nothing about adoption over time.
- Hybrids are 99.8% automatic, petrol 84.6% manual (chi-square p < 0.001). Gearbox and fuel type are close to the same variable here.

### What I'd tell the dealer

- Sell running costs model by model, not fleet-wide. On these listings a Yaris hybrid pays back against a Yaris petrol in under four years at 12,000 miles a year. A blanket "hybrids save money" message doesn't survive the numbers.
- Source more hybrids up to £10k. They are 117 of the 2,812 listings in that band, all older Yaris, Auris and Prius.
- Track hybrid share of sales by price band. It is 31.0% overall and 4% at the bottom.

## How it works

`Analysis.ipynb` runs top to bottom.

- Validation: checks missing values, category levels, engine sizes and mpg, then drops the 6 rows with `engineSize` 0 and the 212 registrations before 2013 (3.1%), leaving 6,520. The 11 rows with mpg under 10 stay in.
- Tests: Shapiro-Wilk on 500-row samples rejects normality for price, mpg, tax and mileage, so hybrid vs petrol comparisons use Mann-Whitney U. Chi-square tests transmission against fuel type.
- Cost model: fuel cost per mile is `4.546 * 1.45 / mpg` (liters per gallon times £ per liter), road tax is spread over 12,000 miles a year and break-even is `price premium / (fuel saving + tax saving per mile)`.
- Depreciation: `scipy.stats.linregress` of price on mileage, per fuel type and per model.
- `generate_figures.py` rebuilds the four charts above into `images/`.

## Run it

```bash
git clone https://github.com/marek-ryan/used-car-market-analysis.git
cd used-car-market-analysis
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python generate_figures.py
jupyter notebook Analysis.ipynb
```

Needs Python 3.12 or newer. Tested on 3.13 with pandas 3.1; `generate_figures.py` also runs on 3.12 and 3.14.

## Data

`toyota.csv`, 6,738 used Toyota listings with model, registration year, price (GBP), transmission, mileage, fuel type, road tax, manufacturer mpg and engine size. Registrations run 1998 to 2020.

## Stack

Python, pandas, NumPy, SciPy, matplotlib, seaborn, Jupyter.
