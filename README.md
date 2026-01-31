# Used Car Sales Analysis - Toyota Dataset

A comprehensive exploratory data analysis (EDA) of **6,738 used Toyota vehicle sales records**, examining factors that influence hybrid vehicle adoption and providing data-driven recommendations for promoting environmentally-friendly cars.

## Executive Summary

### Key Findings

| Metric | Hybrid | Petrol | Difference |
|--------|--------|--------|------------|
| Average Price | £17,292 | £9,975 | +73% |
| Average MPG | 75.3 | 58.3 | +29% |
| Average Tax | £61 | £104 | -42% |
| Market Share | 31% | 60% | - |

### Strategic Recommendations

1. **Target mid-range buyers**: Hybrid dominates in the £15-25k price segment
2. **Emphasize total cost of ownership**: Lower fuel and tax costs offset higher purchase price
3. **Introduce budget hybrid**: Aygo-equivalent hybrid could capture significant market share
4. **Highlight value retention**: Hybrids depreciate slower than petrol vehicles

---

## Table of Contents

- [Dataset Overview](#dataset-overview)
- [Key Visualizations](#key-visualizations)
- [Analysis Highlights](#analysis-highlights)
- [Technical Details](#technical-details)
- [Installation & Usage](#installation--usage)
- [Project Structure](#project-structure)

---

## Dataset Overview

The dataset contains **6,738 used Toyota vehicle sales records** with the following features:

| Column | Description | Type |
|--------|-------------|------|
| `model` | Toyota model name | Categorical |
| `year` | Registration year | Numeric (1998-2020) |
| `price` | Sale price in GBP | Numeric |
| `transmission` | Manual/Automatic/Semi-Auto/Other | Categorical |
| `mileage` | Odometer reading | Numeric |
| `fuelType` | Petrol/Hybrid/Diesel/Other | Categorical |
| `tax` | Annual road tax | Numeric |
| `mpg` | Miles per gallon | Numeric |
| `engineSize` | Engine displacement in litres | Numeric |

**Data Quality**: After cleaning (removing 6 records with invalid engine size), 6,520 records from 2013+ were used for the main analysis.

---

## Key Visualizations

### 1. Sales Distribution by Fuel Type

![Sales Distribution](figures/01_sales_distribution.png)

Petrol vehicles dominate overall sales volume, but hybrid vehicles have captured a significant 31% market share in the used car market.

---

### 2. Price and MPG Comparison

![Price and MPG Comparison](figures/02_price_mpg_comparison.png)

Hybrid vehicles command a 73% price premium (£17,292 vs £9,975) but offer 29% better fuel economy (75.3 vs 58.3 MPG).

---

### 3. Break-Even Analysis: Total Cost of Ownership

![Break-Even Analysis](figures/03_breakeven_analysis.png)

This analysis calculates when hybrid running cost savings (fuel + tax) offset the higher purchase price:

- **Fuel savings**: Hybrid costs less per mile due to better MPG
- **Tax savings**: Hybrid vehicles average £43/year lower road tax
- **Green zone**: Shows cumulative savings after break-even point

---

### 4. Depreciation Analysis

![Depreciation Analysis](figures/04_depreciation_analysis.png)

Hybrid vehicles retain value better than petrol counterparts:

| Fuel Type | Depreciation per 10k miles |
|-----------|---------------------------|
| Hybrid | £796 |
| Petrol | £1,209 |
| Diesel | £1,699 |

**Key Insight**: Hybrids lose 34% less value per mile driven compared to petrol vehicles.

---

### 5. Market Trends Over Time

![Time Trends](figures/05_time_trends.png)

- Hybrid market share has grown consistently from 2013-2020
- The 2017 road tax reforms created a notable inflection point
- Hybrid sales growth is outpacing petrol in recent years

---

### 6. Model-Specific Analysis

![Model Analysis](figures/06_model_analysis.png)

**Top Sellers**: Aygo, Yaris, Auris, C-HR, RAV4

**Key Insights**:
- Aygo (top seller) has NO hybrid variant - major market opportunity
- Premium models (C-HR, RAV4, Corolla) show >50% hybrid penetration
- Yaris hybrid underperforms petrol version due to price sensitivity in budget segment

---

### 7. Distribution Comparison

![Distribution Comparison](figures/07_distributions.png)

Distribution analysis reveals:
- **Price**: Hybrid distribution shifted right (higher prices)
- **MPG**: Clear separation with hybrid concentrated in 65-85 MPG range
- **Tax**: Hybrid vehicles clustered at lower tax brackets
- **Mileage**: Similar distributions, hybrid slightly higher average

---

### 8. Feature Correlations

![Correlation Heatmap](figures/08_correlation_heatmap.png)

**Strongest correlations with hybrid status**:
- MPG: +0.50 (strong positive)
- Engine Size: +0.53 (strong positive)
- Price: +0.48 (moderate positive)
- Tax: -0.30 (moderate negative)

---

## Analysis Highlights

### Statistical Validation

All claims validated using Mann-Whitney U tests at significance level α = 0.05:

| Comparison | p-value | Result |
|------------|---------|--------|
| Price difference | < 0.001 | Statistically significant |
| MPG difference | < 0.001 | Statistically significant |
| Tax difference | < 0.001 | Statistically significant |
| Mileage difference | < 0.001 | Statistically significant |

### Market Segmentation

| Segment | Price Range | Hybrid Share | Dominant Fuel |
|---------|-------------|--------------|---------------|
| Budget | < £10,000 | 8% | Petrol (91%) |
| Mid-Low | £10,000 - £15,000 | 35% | Mixed |
| Mid-High | £15,000 - £20,000 | 58% | Hybrid |
| Premium | > £20,000 | 52% | Hybrid |

### Business Recommendations

1. **Marketing Strategy**
   - Lead with total cost of ownership messaging, not purchase price
   - Target high-mileage drivers who will see faster ROI
   - Emphasize better resale value for financially-minded buyers

2. **Product Strategy**
   - Introduce budget hybrid to compete with Aygo
   - Expand hybrid options in best-selling models
   - Consider hybrid-only positioning for premium models

3. **Pricing Strategy**
   - Bundle maintenance/fuel savings into financing discussions
   - Offer trade-in premiums for hybrid vehicles
   - Highlight tax advantages prominently

---

## Technical Details

### Libraries Used

```python
pandas>=1.3.0      # Data manipulation
numpy>=1.21.0      # Numerical operations
matplotlib>=3.4.0  # Visualization
seaborn>=0.11.0    # Statistical visualization
scipy>=1.7.0       # Statistical testing
```

### Key Assumptions

| Parameter | Value | Source |
|-----------|-------|--------|
| Petrol price | £1.45/litre | UK average (2020) |
| Annual mileage | 12,000 miles | UK average |
| Ownership period | 5 years | Standard TCO calculation |

### Methodology

1. **Data Cleaning**: Removed records with zero engine size, filtered to 2013+ vehicles
2. **Feature Engineering**: Created derived columns (age, is_hybrid, annual_fuel_cost, tco_5year)
3. **Statistical Testing**: Used non-parametric tests (Mann-Whitney U) due to non-normal distributions
4. **Depreciation Analysis**: Linear regression of price vs mileage by fuel type

---

## Installation & Usage

### Prerequisites

- Python 3.8+
- Jupyter Notebook or JupyterLab

### Setup

```bash
# Clone the repository
git clone https://github.com/marek-ryan/EDA-Used-car-sales-.git
cd EDA-Used-car-sales-

# Install dependencies
pip install pandas numpy matplotlib seaborn scipy jupyter

# Launch Jupyter
jupyter notebook Analysis.ipynb
```

### Regenerate Figures

```bash
python generate_figures.py
```

---

## Project Structure

```
EDA-Used-car-sales-/
│
├── Analysis.ipynb           # Main Jupyter notebook with full analysis
├── toyota.csv               # Dataset (6,738 vehicle records)
├── generate_figures.py      # Script to regenerate visualizations
├── README.md                # This documentation file
│
├── figures/                 # Generated visualization images
│   ├── 01_sales_distribution.png
│   ├── 02_price_mpg_comparison.png
│   ├── 03_breakeven_analysis.png
│   ├── 04_depreciation_analysis.png
│   ├── 05_time_trends.png
│   ├── 06_model_analysis.png
│   ├── 07_distributions.png
│   └── 08_correlation_heatmap.png
│
└── Used Car Sales Assignment.pdf  # Original assignment brief
```

---

## Key Conclusions

1. **Hybrid vehicles are financially viable** for buyers who drive more than average or plan long-term ownership

2. **The budget segment presents a gap** - introducing an affordable hybrid could significantly increase market share

3. **Hybrid adoption is growing** - trends show increasing market share year-over-year, especially post-2017

4. **Premium buyers prefer hybrid** - in segments above £15k, hybrid vehicles outsell petrol

5. **Hybrids retain value better** - slower depreciation partially offsets the higher purchase price

---

## Author

Analysis conducted as part of data analysis coursework.

## License

This project is for educational purposes. Dataset sourced from public used car listings.
