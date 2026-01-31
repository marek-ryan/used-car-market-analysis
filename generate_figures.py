"""
Script to generate and save visualizations for README documentation.
"""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
from scipy.stats import linregress
import warnings
import os

warnings.filterwarnings('ignore')

# Configuration
YEAR_FILTER = 2013
DATA_YEAR = 2020
PETROL_PRICE_PER_LITRE = 1.45
LITRES_PER_GALLON = 4.546
ANNUAL_MILEAGE = 12000
OWNERSHIP_YEARS = 5

COLORS = {
    'Petrol': '#3498db',
    'Hybrid': '#27ae60',
    'Diesel': '#e74c3c',
    'Other': '#9b59b6'
}

# Set style
plt.style.use('seaborn-v0_8-whitegrid')
plt.rcParams['figure.dpi'] = 150
plt.rcParams['savefig.dpi'] = 150
plt.rcParams['font.size'] = 10

# Create figures directory
os.makedirs('figures', exist_ok=True)

# Load and prepare data
print("Loading data...")
df = pd.read_csv('toyota.csv')
df_clean = df[df.engineSize > 0].copy()
df_filtered = df_clean[df_clean.year >= YEAR_FILTER].copy()

# Helper functions
def calculate_annual_fuel_cost(mpg, annual_miles=ANNUAL_MILEAGE):
    gallons_needed = annual_miles / mpg
    litres_needed = gallons_needed * LITRES_PER_GALLON
    return litres_needed * PETROL_PRICE_PER_LITRE

def calculate_total_cost_of_ownership(price, tax, mpg, years=OWNERSHIP_YEARS):
    annual_fuel = calculate_annual_fuel_cost(mpg)
    return price + (annual_fuel * years) + (tax * years)

def format_currency(value):
    return f'£{value:,.0f}'

# Add derived columns
df_filtered['age'] = DATA_YEAR - df_filtered['year']
df_filtered['is_hybrid'] = (df_filtered['fuelType'] == 'Hybrid').astype(int)
df_filtered['annual_fuel_cost'] = df_filtered['mpg'].apply(calculate_annual_fuel_cost)
df_filtered['tco_5year'] = df_filtered.apply(
    lambda x: calculate_total_cost_of_ownership(x['price'], x['tax'], x['mpg']), axis=1
)

hybrid = df_filtered[df_filtered['fuelType'] == 'Hybrid']
petrol = df_filtered[df_filtered['fuelType'] == 'Petrol']

# Calculate key metrics
avg_hybrid = df_filtered[df_filtered['fuelType'] == 'Hybrid'].agg({
    'price': 'mean', 'tax': 'mean', 'mpg': 'mean'
})
avg_petrol = df_filtered[df_filtered['fuelType'] == 'Petrol'].agg({
    'price': 'mean', 'tax': 'mean', 'mpg': 'mean'
})

price_premium = avg_hybrid['price'] - avg_petrol['price']
hybrid_fuel_cost_per_mile = (LITRES_PER_GALLON * PETROL_PRICE_PER_LITRE) / avg_hybrid['mpg']
petrol_fuel_cost_per_mile = (LITRES_PER_GALLON * PETROL_PRICE_PER_LITRE) / avg_petrol['mpg']
fuel_savings_per_mile = petrol_fuel_cost_per_mile - hybrid_fuel_cost_per_mile
tax_savings_per_year = avg_petrol['tax'] - avg_hybrid['tax']
tax_savings_per_mile = tax_savings_per_year / ANNUAL_MILEAGE
total_savings_per_mile = fuel_savings_per_mile + tax_savings_per_mile
breakeven_miles = price_premium / total_savings_per_mile

# =============================================================================
# FIGURE 1: Sales Distribution by Fuel Type
# =============================================================================
print("Generating Figure 1: Sales Distribution...")
fig, axes = plt.subplots(1, 2, figsize=(14, 5))

# Pie chart
ax1 = axes[0]
fuel_counts = df_filtered['fuelType'].value_counts()
colors_pie = [COLORS.get(ft, 'gray') for ft in fuel_counts.index]
wedges, texts, autotexts = ax1.pie(fuel_counts, labels=fuel_counts.index, autopct='%1.1f%%',
                                    colors=colors_pie, startangle=90, explode=[0.02]*len(fuel_counts))
ax1.set_title('Sales Distribution by Fuel Type', fontweight='bold', fontsize=12)

# Bar chart
ax2 = axes[1]
bars = ax2.bar(fuel_counts.index, fuel_counts.values, color=colors_pie, edgecolor='black')
ax2.set_xlabel('Fuel Type')
ax2.set_ylabel('Number of Sales')
ax2.set_title('Total Sales Count by Fuel Type', fontweight='bold', fontsize=12)
for bar in bars:
    height = bar.get_height()
    ax2.annotate(f'{height:,}', xy=(bar.get_x() + bar.get_width() / 2, height),
                xytext=(0, 3), textcoords="offset points", ha='center', fontsize=10, fontweight='bold')

plt.tight_layout()
plt.savefig('figures/01_sales_distribution.png', bbox_inches='tight', facecolor='white')
plt.close()

# =============================================================================
# FIGURE 2: Price and MPG Comparison
# =============================================================================
print("Generating Figure 2: Price and MPG Comparison...")
fig, axes = plt.subplots(1, 2, figsize=(14, 5))

# Price comparison
ax1 = axes[0]
price_data = df_filtered[df_filtered['fuelType'].isin(['Hybrid', 'Petrol'])].groupby('fuelType')['price'].mean()
bars1 = ax1.bar(price_data.index, price_data.values, color=[COLORS['Hybrid'], COLORS['Petrol']], edgecolor='black')
ax1.set_ylabel('Average Price (£)')
ax1.set_title('Average Price: Hybrid vs Petrol', fontweight='bold', fontsize=12)
for bar in bars1:
    height = bar.get_height()
    ax1.annotate(f'£{height:,.0f}', xy=(bar.get_x() + bar.get_width() / 2, height),
                xytext=(0, 3), textcoords="offset points", ha='center', fontsize=11, fontweight='bold')

# MPG comparison
ax2 = axes[1]
mpg_data = df_filtered[df_filtered['fuelType'].isin(['Hybrid', 'Petrol'])].groupby('fuelType')['mpg'].mean()
bars2 = ax2.bar(mpg_data.index, mpg_data.values, color=[COLORS['Hybrid'], COLORS['Petrol']], edgecolor='black')
ax2.set_ylabel('Average MPG')
ax2.set_title('Average MPG: Hybrid vs Petrol', fontweight='bold', fontsize=12)
for bar in bars2:
    height = bar.get_height()
    ax2.annotate(f'{height:.1f}', xy=(bar.get_x() + bar.get_width() / 2, height),
                xytext=(0, 3), textcoords="offset points", ha='center', fontsize=11, fontweight='bold')

plt.tight_layout()
plt.savefig('figures/02_price_mpg_comparison.png', bbox_inches='tight', facecolor='white')
plt.close()

# =============================================================================
# FIGURE 3: Break-Even Analysis
# =============================================================================
print("Generating Figure 3: Break-Even Analysis...")
fig, axes = plt.subplots(1, 2, figsize=(16, 6))

miles_range = np.arange(0, 150001, 1000)
hybrid_costs = avg_hybrid['price'] + (miles_range * hybrid_fuel_cost_per_mile) + \
               (miles_range / ANNUAL_MILEAGE * avg_hybrid['tax'])
petrol_costs = avg_petrol['price'] + (miles_range * petrol_fuel_cost_per_mile) + \
               (miles_range / ANNUAL_MILEAGE * avg_petrol['tax'])

# TCO comparison
ax1 = axes[0]
ax1.plot(miles_range/1000, hybrid_costs/1000, color=COLORS['Hybrid'], linewidth=2.5, label='Hybrid')
ax1.plot(miles_range/1000, petrol_costs/1000, color=COLORS['Petrol'], linewidth=2.5, label='Petrol')
ax1.axvline(x=breakeven_miles/1000, color='red', linestyle='--', linewidth=2,
            label=f'Break-even: {breakeven_miles/1000:.0f}k miles')
ax1.fill_between(miles_range/1000, hybrid_costs/1000, petrol_costs/1000,
                 where=(miles_range > breakeven_miles), alpha=0.3, color='green')
ax1.fill_between(miles_range/1000, hybrid_costs/1000, petrol_costs/1000,
                 where=(miles_range <= breakeven_miles), alpha=0.3, color='red')
ax1.set_xlabel('Cumulative Mileage (thousands)', fontsize=11)
ax1.set_ylabel('Total Cost of Ownership (£ thousands)', fontsize=11)
ax1.set_title('Total Cost of Ownership: Hybrid vs Petrol', fontweight='bold', fontsize=12)
ax1.legend(loc='upper left', fontsize=10)
ax1.grid(alpha=0.3)
ax1.set_xlim(0, 150)

# Savings over time
ax2 = axes[1]
savings = petrol_costs - hybrid_costs
ax2.fill_between(miles_range/1000, savings/1000, 0, where=(savings >= 0), alpha=0.6, color='green', label='Hybrid Saves Money')
ax2.fill_between(miles_range/1000, savings/1000, 0, where=(savings < 0), alpha=0.6, color='red', label='Petrol Saves Money')
ax2.axhline(y=0, color='black', linewidth=1)
ax2.axvline(x=breakeven_miles/1000, color='black', linestyle='--', linewidth=2)
ax2.set_xlabel('Cumulative Mileage (thousands)', fontsize=11)
ax2.set_ylabel('Cumulative Savings (£ thousands)', fontsize=11)
ax2.set_title('Cumulative Savings: Hybrid vs Petrol', fontweight='bold', fontsize=12)
ax2.legend(fontsize=10)
ax2.grid(alpha=0.3)
ax2.set_xlim(0, 150)

# Add 5-year annotation
five_year_miles = 5 * ANNUAL_MILEAGE
idx = five_year_miles // 1000
five_year_savings = savings[idx]
ax2.annotate(f'5-year savings:\n{format_currency(five_year_savings)}',
             xy=(five_year_miles/1000, five_year_savings/1000),
             xytext=(80, five_year_savings/1000 + 2),
             fontsize=10, fontweight='bold',
             arrowprops=dict(arrowstyle='->', color='black'))

plt.tight_layout()
plt.savefig('figures/03_breakeven_analysis.png', bbox_inches='tight', facecolor='white')
plt.close()

# =============================================================================
# FIGURE 4: Depreciation Analysis
# =============================================================================
print("Generating Figure 4: Depreciation Analysis...")
fig, axes = plt.subplots(1, 2, figsize=(16, 6))

# Scatter with regression
ax1 = axes[0]
for fuel, color in [('Hybrid', COLORS['Hybrid']), ('Petrol', COLORS['Petrol'])]:
    subset = df_filtered[df_filtered['fuelType'] == fuel]
    ax1.scatter(subset['mileage']/1000, subset['price']/1000, alpha=0.3, s=15, c=color, label=f'{fuel}')

    if len(subset) > 50:
        z = np.polyfit(subset['mileage'], subset['price'], 1)
        p = np.poly1d(z)
        x_line = np.linspace(subset['mileage'].min(), subset['mileage'].max(), 100)
        ax1.plot(x_line/1000, p(x_line)/1000, c=color, linewidth=2.5, linestyle='--')

ax1.set_xlabel('Mileage (thousands)', fontsize=11)
ax1.set_ylabel('Price (£ thousands)', fontsize=11)
ax1.set_title('Price vs Mileage: Depreciation Comparison', fontweight='bold', fontsize=12)
ax1.legend(fontsize=10)
ax1.grid(alpha=0.3)

# Depreciation rates bar chart
ax2 = axes[1]
depreciation_stats = []
for fuel in ['Hybrid', 'Petrol', 'Diesel']:
    subset = df_filtered[df_filtered['fuelType'] == fuel]
    if len(subset) > 50:
        slope, intercept, r_value, p_value, std_err = linregress(subset['mileage'], subset['price'])
        depreciation_stats.append({
            'Fuel Type': fuel,
            'Depreciation (£/10k miles)': abs(slope) * 10000
        })

dep_df = pd.DataFrame(depreciation_stats)
bars = ax2.bar(dep_df['Fuel Type'], dep_df['Depreciation (£/10k miles)'],
               color=[COLORS.get(ft, 'gray') for ft in dep_df['Fuel Type']], edgecolor='black')
ax2.set_xlabel('Fuel Type', fontsize=11)
ax2.set_ylabel('Depreciation per 10,000 miles (£)', fontsize=11)
ax2.set_title('Depreciation Rate Comparison\n(Lower = Better Value Retention)', fontweight='bold', fontsize=12)
ax2.grid(axis='y', alpha=0.3)

for bar in bars:
    height = bar.get_height()
    ax2.annotate(f'£{height:,.0f}', xy=(bar.get_x() + bar.get_width() / 2, height),
                xytext=(0, 3), textcoords="offset points", ha='center', fontsize=11, fontweight='bold')

plt.tight_layout()
plt.savefig('figures/04_depreciation_analysis.png', bbox_inches='tight', facecolor='white')
plt.close()

# =============================================================================
# FIGURE 5: Time Trends
# =============================================================================
print("Generating Figure 5: Time Trends...")
fig, axes = plt.subplots(1, 2, figsize=(14, 5))

yearly_sales = df_filtered.groupby(['year', 'fuelType']).size().unstack(fill_value=0)
yearly_sales['Total'] = yearly_sales.sum(axis=1)
yearly_sales['Hybrid_Share'] = (yearly_sales['Hybrid'] / yearly_sales['Total'] * 100).round(1)

# Sales trend
ax1 = axes[0]
years = yearly_sales.index
for fuel in ['Petrol', 'Hybrid', 'Diesel']:
    if fuel in yearly_sales.columns:
        ax1.plot(years, yearly_sales[fuel], marker='o', linewidth=2,
                 color=COLORS[fuel], label=fuel, markersize=8)
ax1.set_xlabel('Year', fontsize=11)
ax1.set_ylabel('Number of Sales', fontsize=11)
ax1.set_title('Sales Volume Trend by Fuel Type', fontweight='bold', fontsize=12)
ax1.legend(fontsize=10)
ax1.grid(alpha=0.3)
ax1.set_xticks(years)

# Market share trend
ax2 = axes[1]
bars = ax2.bar(years, yearly_sales['Hybrid_Share'], color=COLORS['Hybrid'], edgecolor='black')
ax2.axhline(y=yearly_sales['Hybrid_Share'].mean(), color='red', linestyle='--', linewidth=2,
            label=f'Average: {yearly_sales["Hybrid_Share"].mean():.1f}%')
ax2.set_xlabel('Year', fontsize=11)
ax2.set_ylabel('Hybrid Market Share (%)', fontsize=11)
ax2.set_title('Hybrid Market Share Trend', fontweight='bold', fontsize=12)
ax2.legend(fontsize=10)
ax2.grid(axis='y', alpha=0.3)
ax2.set_xticks(years)

for i, v in enumerate(yearly_sales['Hybrid_Share']):
    ax2.text(years[i], v + 0.8, f'{v:.0f}%', ha='center', fontsize=9, fontweight='bold')

plt.tight_layout()
plt.savefig('figures/05_time_trends.png', bbox_inches='tight', facecolor='white')
plt.close()

# =============================================================================
# FIGURE 6: Top Models Analysis
# =============================================================================
print("Generating Figure 6: Top Models Analysis...")
fig, axes = plt.subplots(1, 2, figsize=(14, 7))

top_models = df_filtered.groupby('model').size().nlargest(10).index
df_top = df_filtered[df_filtered['model'].isin(top_models)]

# Sales by model
ax1 = axes[0]
model_fuel_counts = df_top.groupby(['model', 'fuelType']).size().unstack(fill_value=0)
model_fuel_counts = model_fuel_counts.reindex(columns=['Petrol', 'Hybrid', 'Diesel', 'Other'], fill_value=0)
model_order = model_fuel_counts.sum(axis=1).sort_values(ascending=True).index
model_fuel_counts.loc[model_order].plot(kind='barh', stacked=True, ax=ax1,
                                         color=[COLORS.get(c, 'gray') for c in model_fuel_counts.columns],
                                         edgecolor='black')
ax1.set_xlabel('Number of Sales', fontsize=11)
ax1.set_ylabel('Model', fontsize=11)
ax1.set_title('Top 10 Models: Sales by Fuel Type', fontweight='bold', fontsize=12)
ax1.legend(title='Fuel Type', loc='lower right', fontsize=9)
ax1.grid(axis='x', alpha=0.3)

# Hybrid penetration
ax2 = axes[1]
hybrid_pct = (model_fuel_counts.get('Hybrid', 0) / model_fuel_counts.sum(axis=1) * 100).sort_values()
colors_bar = ['#27ae60' if x > 50 else '#3498db' for x in hybrid_pct.values]
hybrid_pct.plot(kind='barh', ax=ax2, color=colors_bar, edgecolor='black')
ax2.axvline(x=50, color='red', linestyle='--', linewidth=2, label='50% threshold')
ax2.set_xlabel('Hybrid Market Share (%)', fontsize=11)
ax2.set_ylabel('Model', fontsize=11)
ax2.set_title('Hybrid Penetration by Model', fontweight='bold', fontsize=12)
ax2.legend(fontsize=10)
ax2.grid(axis='x', alpha=0.3)

for i, v in enumerate(hybrid_pct.values):
    ax2.text(v + 1, i, f'{v:.0f}%', va='center', fontsize=9, fontweight='bold')

plt.tight_layout()
plt.savefig('figures/06_model_analysis.png', bbox_inches='tight', facecolor='white')
plt.close()

# =============================================================================
# FIGURE 7: Distribution Comparison
# =============================================================================
print("Generating Figure 7: Distribution Comparison...")
fig, axes = plt.subplots(2, 2, figsize=(14, 10))

plot_vars = [('price', 'Price (£)'), ('mpg', 'MPG'), ('tax', 'Annual Tax (£)'), ('mileage', 'Mileage')]

for idx, (var, label) in enumerate(plot_vars):
    ax = axes[idx // 2, idx % 2]

    for fuel in ['Petrol', 'Hybrid']:
        subset = df_filtered[df_filtered['fuelType'] == fuel][var]
        sns.kdeplot(data=subset, ax=ax, color=COLORS[fuel],
                   label=f'{fuel} (mean={subset.mean():,.0f})',
                   linewidth=2, fill=True, alpha=0.3)

    ax.set_xlabel(label, fontsize=11)
    ax.set_ylabel('Density', fontsize=11)
    ax.set_title(f'Distribution of {label}', fontweight='bold', fontsize=12)
    ax.legend(fontsize=9)
    ax.grid(alpha=0.3)

plt.suptitle('Distribution Comparison: Hybrid vs Petrol', fontsize=14, fontweight='bold')
plt.tight_layout()
plt.savefig('figures/07_distributions.png', bbox_inches='tight', facecolor='white')
plt.close()

# =============================================================================
# FIGURE 8: Correlation Heatmap
# =============================================================================
print("Generating Figure 8: Correlation Heatmap...")
fig, ax = plt.subplots(figsize=(10, 8))

numeric_cols = ['year', 'price', 'mileage', 'tax', 'mpg', 'engineSize', 'is_hybrid']
corr_matrix = df_filtered[numeric_cols].corr()
mask = np.triu(np.ones_like(corr_matrix, dtype=bool))

sns.heatmap(corr_matrix, mask=mask, annot=True, cmap='RdYlGn', center=0,
            fmt='.2f', linewidths=0.5, ax=ax, cbar_kws={'label': 'Correlation'})
ax.set_title('Correlation Matrix', fontweight='bold', fontsize=14)

plt.tight_layout()
plt.savefig('figures/08_correlation_heatmap.png', bbox_inches='tight', facecolor='white')
plt.close()

print("\nAll figures generated successfully!")
print(f"Break-even point: {breakeven_miles:,.0f} miles")
print(f"Hybrid price premium: £{price_premium:,.0f}")
print(f"Average hybrid MPG: {avg_hybrid['mpg']:.1f}")
print(f"Average petrol MPG: {avg_petrol['mpg']:.1f}")
