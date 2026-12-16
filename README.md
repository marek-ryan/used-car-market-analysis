# Used Car Market Analysis

This project compares hybrid and petrol cars across 6,738 UK used Toyota listings and works out how long a hybrid takes to pay back its price premium. At 12,000 miles a year that is 21 years on the fleet average (all models averaged together), but 3.7 years for a Yaris hybrid against a Yaris petrol.

![Hybrid price premium and years to pay it back, by model and fleet average](images/breakeven.png)

## In short

- Hybrids sit at the top of the market: 4% of listings up to £10k, 77% over £20k.
- Within one model a hybrid pays back its premium in 3.7 to 8.9 years, not the 21 the fleet average suggests.
- The fleet average figure is mostly down to model mix. Almost half the petrol listings are Aygos, which have no hybrid.

## The brief

A UK used-car dealer wants to sell more hybrid and electric cars before new cars must be zero emission from 2030. It sold no electric cars last year, so hybrids stand in. The brief asks how hybrid sales differ from the other fuel types and what would make hybrids more appealing.

The brief and dataset come from a data science course case study. I later added hypothesis tests, a running-cost model and depreciation fits.

## Findings

6,509 listings after cleaning: 60.5% petrol, 31.0% hybrid, 6.9% diesel, 1.6% other.

### Hybrid share by price

![Fuel type share by price band, with hybrid share rising from 4% to 77%](images/fuel_mix_by_price.png)

- Hybrid share climbs with every price band.
- The 117 hybrids up to £10k are all older Yaris, Auris and Prius.

### Model mix

![Top 10 models by listings, split by fuel type](images/model_mix.png)

- Aygo has no hybrid and makes up 1,768 of the 2,812 listings up to £10k.
- Yaris is the most listed model but only 27% hybrid. C-HR, Auris, Corolla, RAV4 and Prius are mostly hybrid.

### Hybrid vs petrol

| | Hybrid | Petrol |
|---|---|---|
| Listings | 2,020 | 3,937 |
| Mean price | £17,292 | £9,974 |
| Median price | £16,535 | £9,250 |
| Mean mpg | 75.3 | 58.4 |
| Mean road tax | £61 | £104 |
| Mean mileage | 23,957 | 18,160 |

![Price and mpg distributions for hybrid and petrol, with medians](images/hybrid_vs_petrol.png)

- Hybrids list 73% higher on average and claim 29% better mpg.
- Every gap is significant (Mann-Whitney U, p < 0.001), as expected at this sample size.

### Does a hybrid pay for itself?

- On the fleet average, no: 21 years. That figure mostly reflects the cheap Aygos on the petrol side.
- Within one model it pays back in 3.7 to 8.9 years (chart at the top), Yaris fastest and RAV4 slowest.
- Even within one model the cars differ. The Yaris hybrids are older with more miles, so the true premium is likely higher.
- Costs use manufacturer mpg and ignore resale, insurance and servicing.

### Depreciation

![Price against mileage for hybrid, petrol and diesel, with fitted lines](images/depreciation.png)

- Per 10,000 miles, hybrids lose £1,621 and petrol £1,152.
- That is 7.7% of their price at zero miles for hybrids, 9.5% for petrol.
- The fits use mileage only, no age, so they are rough.

### Registration year and gearbox

- Hybrid share by registration year runs 24% to 39%, no trend. Registration is not sale year, so it says nothing about adoption.
- Hybrids are 99.8% automatic, petrol 84.6% manual. So knowing the fuel type mostly tells you the gearbox.

## What I'd tell the dealer

- Advertise the running-cost saving for each model. A Yaris hybrid pays back in under four years.
- Source more hybrids up to £10k, where they are 117 of 2,812 listings.
- Track hybrid share by price band: 31.0% overall, 4% at the bottom.

## How it works

`Analysis.ipynb` runs top to bottom.

- Cleaning drops `engineSize` 0, mpg under 10 (`MIN_MPG`) and registrations before 2013. `toyota.csv` is untouched.
- Shapiro-Wilk rejects normality, so comparisons use Mann-Whitney U. Chi-square tests gearbox against fuel type.
- Break-even is `price premium / (fuel saving + tax saving per mile)`, fuel cost per mile `4.546 * 1.45 / mpg`.
- Depreciation is `scipy.stats.linregress` of price on mileage, per fuel type and model.
- `generate_figures.py` rebuilds the five charts into `images/`.

## Run it

```bash
git clone https://github.com/marek-ryan/used-car-market-analysis.git
cd used-car-market-analysis
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python generate_figures.py
jupyter notebook Analysis.ipynb
```

Needs Python 3.12 or newer.

## Data

`toyota.csv`, 6,738 used Toyota listings with model, registration year, price (GBP), transmission, mileage, fuel type, road tax, manufacturer mpg and engine size. Registrations run 1998 to 2020.

## Stack

Python, pandas, NumPy, SciPy, matplotlib, seaborn, Jupyter.
