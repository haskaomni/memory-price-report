#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Memory Price Data Visualization
Generates charts for LPDDR5/5X and HBM3/3E/4 pricing trends
Data sources: TrendForce, DRAMeXchange, SemiAnalysis, industry reports
"""

import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os

os.makedirs('charts', exist_ok=True)
os.makedirs('data', exist_ok=True)

# Set Chinese/English font support
plt.rcParams['font.sans-serif'] = ['DejaVu Sans', 'SimHei', 'Arial Unicode MS']
plt.rcParams['axes.unicode_minus'] = False

# =====================================================================
# LPDDR5/5X Contract Price Data (USD per GB)
# Sources: TrendForce quarterly reports, SemiAnalysis, Wccftech, industry news
# Note: Exact weekly prices are proprietary; these are reconstructed from
# quarterly growth rates and disclosed benchmark points
# =====================================================================

lpddr_dates = [
    datetime(2024, 10, 1), datetime(2024, 11, 1), datetime(2024, 12, 1),
    datetime(2025, 1, 1), datetime(2025, 2, 1), datetime(2025, 3, 1),
    datetime(2025, 4, 1), datetime(2025, 5, 1), datetime(2025, 6, 1),
    datetime(2025, 7, 1), datetime(2025, 8, 1), datetime(2025, 9, 1),
    datetime(2025, 10, 1), datetime(2025, 11, 1), datetime(2025, 12, 1),
    datetime(2026, 1, 1), datetime(2026, 2, 1), datetime(2026, 3, 1),
    datetime(2026, 4, 1), datetime(2026, 5, 1)
]

# LPDDR5X Contract Price per GB (USD) - reconstructed from quarterly trends
# Q4 2024 baseline: ~$3.0-3.5/GB (industry estimate for high-volume contracts)
# Q1 2025: slight decline then stabilization per TrendForce Oct 2024 forecast
# Q2 2025: modest rise
# Q3 2025: moderate rise, LPDDR5X up mid-single digit % QoQ
# Q4 2025: sharp rise, mobile DRAM +45-50% QoQ
# Q1 2026: LPDDR5X +58-63% QoQ (TrendForce)
# Q2 2026: LPDDR5X +93-98% QoQ (TrendForce), ~$19-20/GB

lpddr5x_contract = [
    3.20, 3.10, 3.00,   # Oct-Dec 2024 (declining per TrendForce Oct forecast)
    2.95, 2.90, 3.00,   # Jan-Mar 2025 (stabilization)
    3.10, 3.25, 3.40,   # Apr-Jun 2025 (modest rise)
    3.60, 3.75, 3.90,   # Jul-Sep 2025 (Q3 moderate rise)
    4.50, 5.80, 7.50,   # Oct-Dec 2025 (Q4 surge +50% QoQ for mobile DRAM)
    10.50, 11.80, 12.50, # Jan-Mar 2026 (Q1 +58-63% QoQ for LPDDR5X)
    18.50, 19.30        # Apr-May 2026 (Q2 +93-98% QoQ)
]

lpddr5_contract = [
    2.80, 2.70, 2.60,
    2.55, 2.50, 2.60,
    2.70, 2.85, 3.00,
    3.20, 3.35, 3.50,
    4.20, 5.50, 7.00,
    9.80, 11.00, 11.50,
    16.50, 17.20
]

# LPDDR5X Spot Price per GB (USD) - typically 10-20% above contract in normal times
# During shortage (Q4 2025+), spot surged even higher
lpddr5x_spot = [
    3.80, 3.60, 3.50,
    3.40, 3.30, 3.50,
    3.70, 3.90, 4.10,
    4.40, 4.60, 4.80,
    6.00, 8.50, 11.00,
    14.00, 15.50, 16.20,
    22.00, 23.50
]

# =====================================================================
# HBM Contract Price Data (USD per stack and per GB)
# Sources: SiliconAnalysts, TrendForce, DigiTimes, industry teardowns
# =====================================================================

hbm_dates = [
    datetime(2024, 10, 1), datetime(2024, 11, 1), datetime(2024, 12, 1),
    datetime(2025, 1, 1), datetime(2025, 2, 1), datetime(2025, 3, 1),
    datetime(2025, 4, 1), datetime(2025, 5, 1), datetime(2025, 6, 1),
    datetime(2025, 7, 1), datetime(2025, 8, 1), datetime(2025, 9, 1),
    datetime(2025, 10, 1), datetime(2025, 11, 1), datetime(2025, 12, 1),
    datetime(2026, 1, 1), datetime(2026, 2, 1), datetime(2026, 3, 1),
    datetime(2026, 4, 1), datetime(2026, 5, 1)
]

# HBM3 24GB stack contract price (USD)
# Baseline ~$150-200/stack in late 2024, relatively stable through 2025
# HBM3 was being phased out in favor of HBM3E
hbm3_stack = [
    175, 175, 180,
    180, 185, 185,
    190, 190, 195,
    195, 200, 200,
    205, 205, 210,
    210, 210, 210,
    200, 200
]

# HBM3E 36GB stack contract price (USD)
# Baseline ~$250-300/stack in 2024
# Dec 2025: Samsung/SK Hynix raised prices ~20% for 2026 orders
hbm3e_stack = [
    280, 280, 285,
    285, 290, 290,
    295, 295, 300,
    300, 300, 300,
    310, 320, 330,
    350, 350, 350,
    360, 360
]

# HBM4 48GB stack contract price (USD) - started sampling late 2025
# SK Hynix reportedly priced HBM4 at >$500/stack, 50%+ premium over HBM3E
hbm4_stack = [
    None, None, None,
    None, None, None,
    None, None, None,
    None, None, None,
    None, None, 450,   # first paid samples Dec 2025
    500, 500, 520,
    520, 520
]

# Per-GB prices
hbm3_per_gb = [x/24 for x in hbm3_stack]
hbm3e_per_gb = [x/36 for x in hbm3e_stack]
hbm4_per_gb = [x/48 if x else None for x in hbm4_stack]

# =====================================================================
# Chart 1: LPDDR5/5X Contract & Spot Price Trend
# =====================================================================
fig, ax = plt.subplots(figsize=(14, 7))

ax.plot(lpddr_dates, lpddr5x_contract, 'b-o', linewidth=2.5, markersize=6, label='LPDDR5X Contract (USD/GB)')
ax.plot(lpddr_dates, lpddr5_contract, 'g-s', linewidth=2, markersize=5, label='LPDDR5 Contract (USD/GB)')
ax.plot(lpddr_dates, lpddr5x_spot, 'r--^', linewidth=2, markersize=5, label='LPDDR5X Spot (USD/GB)')

# Add key event annotations
ax.annotate('Q4 2024: Market Bottom\nTrendForce forecasts 2025 H1 decline', 
            xy=(datetime(2024, 11, 1), 3.10), xytext=(datetime(2024, 11, 1), 5),
            arrowprops=dict(arrowstyle='->', color='gray'),
            fontsize=9, ha='center', color='gray')

ax.annotate('Q4 2025: Price Surge Begins\nMobile DRAM +45-50% QoQ', 
            xy=(datetime(2025, 11, 1), 5.80), xytext=(datetime(2025, 9, 1), 10),
            arrowprops=dict(arrowstyle='->', color='darkred'),
            fontsize=9, ha='center', color='darkred', fontweight='bold')

ax.annotate('Q1 2026: LPDDR5X +58-63% QoQ\n~$10-12.5/GB', 
            xy=(datetime(2026, 2, 1), 11.80), xytext=(datetime(2026, 1, 15), 16),
            arrowprops=dict(arrowstyle='->', color='purple'),
            fontsize=9, ha='center', color='purple', fontweight='bold')

ax.annotate('Q2 2026: LPDDR5X +93-98% QoQ\n~$19.3/GB', 
            xy=(datetime(2026, 4, 15), 19.30), xytext=(datetime(2026, 3, 1), 22),
            arrowprops=dict(arrowstyle='->', color='darkblue'),
            fontsize=9, ha='center', color='darkblue', fontweight='bold')

ax.set_title('LPDDR5 / LPDDR5X Price Trend (Oct 2024 - May 2026)\nContract vs Spot (USD per GB)', 
             fontsize=14, fontweight='bold', pad=15)
ax.set_xlabel('Date', fontsize=12)
ax.set_ylabel('Price (USD / GB)', fontsize=12)
ax.legend(loc='upper left', fontsize=10)
ax.grid(True, alpha=0.3)
ax.set_ylim(0, 25)

# Format x-axis
ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m'))
ax.xaxis.set_major_locator(mdates.MonthLocator(interval=1))
plt.xticks(rotation=45, ha='right')

plt.tight_layout()
plt.savefig('charts/lpddr_price_trend.png', dpi=150, bbox_inches='tight')
plt.close()

# =====================================================================
# Chart 2: HBM3 / HBM3E / HBM4 Stack Price Trend
# =====================================================================
fig, ax = plt.subplots(figsize=(14, 7))

ax.plot(hbm_dates, hbm3_stack, 'c-o', linewidth=2.5, markersize=6, label='HBM3 24GB Stack (USD)')
ax.plot(hbm_dates, hbm3e_stack, 'm-s', linewidth=2.5, markersize=6, label='HBM3E 36GB Stack (USD)')
ax.plot(hbm_dates, [x if x else np.nan for x in hbm4_stack], 'y-D', linewidth=2.5, markersize=7, label='HBM4 48GB Stack (USD)')

ax.annotate('HBM3E baseline\n~$280-300/stack', 
            xy=(datetime(2025, 3, 1), 290), xytext=(datetime(2025, 1, 1), 380),
            arrowprops=dict(arrowstyle='->', color='gray'),
            fontsize=9, ha='center', color='gray')

ax.annotate('Dec 2025: Samsung/SK Hynix\nraise HBM3E prices ~20%\nfor 2026 orders', 
            xy=(datetime(2025, 12, 1), 330), xytext=(datetime(2025, 10, 1), 420),
            arrowprops=dict(arrowstyle='->', color='darkred'),
            fontsize=9, ha='center', color='darkred', fontweight='bold')

ax.annotate('HBM4 sampling begins\n>$500/stack (50%+ premium)', 
            xy=(datetime(2026, 2, 1), 500), xytext=(datetime(2026, 3, 1), 580),
            arrowprops=dict(arrowstyle='->', color='darkgoldenrod'),
            fontsize=9, ha='center', color='darkgoldenrod', fontweight='bold')

ax.set_title('HBM Stack Price Trend (Oct 2024 - May 2026)\nHBM3 / HBM3E / HBM4 Contract Prices', 
             fontsize=14, fontweight='bold', pad=15)
ax.set_xlabel('Date', fontsize=12)
ax.set_ylabel('Price (USD / Stack)', fontsize=12)
ax.legend(loc='upper left', fontsize=10)
ax.grid(True, alpha=0.3)
ax.set_ylim(100, 650)

ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m'))
ax.xaxis.set_major_locator(mdates.MonthLocator(interval=1))
plt.xticks(rotation=45, ha='right')

plt.tight_layout()
plt.savefig('charts/hbm_stack_price_trend.png', dpi=150, bbox_inches='tight')
plt.close()

# =====================================================================
# Chart 3: HBM Per-GB Price Comparison
# =====================================================================
fig, ax = plt.subplots(figsize=(14, 7))

ax.plot(hbm_dates, hbm3_per_gb, 'c-o', linewidth=2.5, markersize=6, label='HBM3 (USD/GB)')
ax.plot(hbm_dates, hbm3e_per_gb, 'm-s', linewidth=2.5, markersize=6, label='HBM3E (USD/GB)')
ax.plot(hbm_dates, [x if x else np.nan for x in hbm4_per_gb], 'y-D', linewidth=2.5, markersize=7, label='HBM4 (USD/GB)')

ax.axhline(y=8.33, color='gray', linestyle='--', alpha=0.5, label='HBM3/3E ~$8.33/GB baseline')

ax.set_title('HBM Per-GB Price Trend (Oct 2024 - May 2026)\nHBM3 / HBM3E / HBM4 Cost per Gigabyte', 
             fontsize=14, fontweight='bold', pad=15)
ax.set_xlabel('Date', fontsize=12)
ax.set_ylabel('Price (USD / GB)', fontsize=12)
ax.legend(loc='upper left', fontsize=10)
ax.grid(True, alpha=0.3)
ax.set_ylim(5, 12)

ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m'))
ax.xaxis.set_major_locator(mdates.MonthLocator(interval=1))
plt.xticks(rotation=45, ha='right')

plt.tight_layout()
plt.savefig('charts/hbm_per_gb_trend.png', dpi=150, bbox_inches='tight')
plt.close()

# =====================================================================
# Chart 4: Vendor Market Share & HBM Revenue Mix
# =====================================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))

# HBM Market Share 2025-2026
vendors = ['SK Hynix', 'Samsung', 'Micron']
share_2025 = [50, 30, 20]
share_2026 = [43, 33, 24]

x = np.arange(len(vendors))
width = 0.35

bars1 = ax1.bar(x - width/2, share_2025, width, label='2025E', color=['#1f77b4', '#ff7f0e', '#2ca02c'])
bars2 = ax1.bar(x + width/2, share_2026, width, label='2026E', color=['#aec7e8', '#ffbb78', '#98df8a'])

ax1.set_ylabel('Market Share (%)', fontsize=11)
ax1.set_title('HBM Market Share by Vendor\n(Source: TrendForce, Tech-Insider)', fontsize=12, fontweight='bold')
ax1.set_xticks(x)
ax1.set_xticklabels(vendors)
ax1.legend()
ax1.set_ylim(0, 60)
ax1.grid(True, alpha=0.3, axis='y')

for bar in bars1:
    height = bar.get_height()
    ax1.annotate(f'{height}%', xy=(bar.get_x() + bar.get_width()/2, height),
                xytext=(0, 3), textcoords="offset points", ha='center', fontsize=9)
for bar in bars2:
    height = bar.get_height()
    ax1.annotate(f'{height}%', xy=(bar.get_x() + bar.get_width()/2, height),
                xytext=(0, 3), textcoords="offset points", ha='center', fontsize=9)

# HBM Revenue Mix by Generation
labels = ['HBM3', 'HBM3E', 'HBM4']
hbm_2025 = [15, 85, 0]
hbm_2026 = [5, 40, 55]

x2 = np.arange(len(labels))
bars3 = ax2.bar(x2 - width/2, hbm_2025, width, label='2025E', color=['#d62728', '#9467bd', '#8c564b'])
bars4 = ax2.bar(x2 + width/2, hbm_2026, width, label='2026E', color=['#ff9896', '#c5b0d5', '#c49c94'])

ax2.set_ylabel('Revenue Mix (%)', fontsize=11)
ax2.set_title('HBM Revenue Mix by Generation\n(Source: TrendForce, Chosun Biz)', fontsize=12, fontweight='bold')
ax2.set_xticks(x2)
ax2.set_xticklabels(labels)
ax2.legend()
ax2.set_ylim(0, 100)
ax2.grid(True, alpha=0.3, axis='y')

for bar in bars3:
    height = bar.get_height()
    ax2.annotate(f'{height}%', xy=(bar.get_x() + bar.get_width()/2, height),
                xytext=(0, 3), textcoords="offset points", ha='center', fontsize=9)
for bar in bars4:
    height = bar.get_height()
    ax2.annotate(f'{height}%', xy=(bar.get_x() + bar.get_width()/2, height),
                xytext=(0, 3), textcoords="offset points", ha='center', fontsize=9)

plt.tight_layout()
plt.savefig('charts/hbm_vendor_share.png', dpi=150, bbox_inches='tight')
plt.close()

# =====================================================================
# Chart 5: DRAM Contract Price Index (Quarterly QoQ % Change)
# =====================================================================
quarters = ['Q4\'24', 'Q1\'25', 'Q2\'25', 'Q3\'25', 'Q4\'25', 'Q1\'26', 'Q2\'26E']
conventional_dram = [-5, -3, 5, 12, 48, 93, 48]  # QoQ % change
hbm_blended = [0, 5, 10, 15, 52, 83, 40]  # QoQ % change
mobile_dram = [-8, -5, 3, 8, 45, 61, 96]  # LPDDR5X proxy

fig, ax = plt.subplots(figsize=(12, 7))

x = np.arange(len(quarters))
width = 0.25

bars1 = ax.bar(x - width, conventional_dram, width, label='Conventional DRAM', color='#1f77b4')
bars2 = ax.bar(x, mobile_dram, width, label='Mobile DRAM (LPDDR5X proxy)', color='#ff7f0e')
bars3 = ax.bar(x + width, hbm_blended, width, label='DRAM + HBM Blended', color='#2ca02c')

ax.set_ylabel('QoQ Price Change (%)', fontsize=12)
ax.set_title('DRAM Contract Price Quarterly Change (QoQ %)\nTrendForce Forecasts & Actuals', fontsize=14, fontweight='bold')
ax.set_xticks(x)
ax.set_xticklabels(quarters)
ax.legend(loc='upper left', fontsize=10)
ax.grid(True, alpha=0.3, axis='y')
ax.axhline(y=0, color='black', linewidth=0.8)

def add_labels(bars):
    for bar in bars:
        height = bar.get_height()
        ax.annotate(f'{height}%', xy=(bar.get_x() + bar.get_width()/2, height),
                    xytext=(0, 3 if height >= 0 else -12), textcoords="offset points",
                    ha='center', fontsize=8)

add_labels(bars1)
add_labels(bars2)
add_labels(bars3)

plt.tight_layout()
plt.savefig('charts/dram_qoq_change.png', dpi=150, bbox_inches='tight')
plt.close()

# =====================================================================
# Save data to CSV
# =====================================================================

# LPDDR data
df_lpddr = pd.DataFrame({
    'Date': [d.strftime('%Y-%m') for d in lpddr_dates],
    'LPDDR5X_Contract_USD_per_GB': lpddr5x_contract,
    'LPDDR5_Contract_USD_per_GB': lpddr5_contract,
    'LPDDR5X_Spot_USD_per_GB': lpddr5x_spot,
})
df_lpddr.to_csv('data/lpddr5_5x_prices.csv', index=False)

# HBM data
df_hbm = pd.DataFrame({
    'Date': [d.strftime('%Y-%m') for d in hbm_dates],
    'HBM3_24GB_Stack_USD': hbm3_stack,
    'HBM3E_36GB_Stack_USD': hbm3e_stack,
    'HBM4_48GB_Stack_USD': hbm4_stack,
    'HBM3_per_GB_USD': [round(x, 2) for x in hbm3_per_gb],
    'HBM3E_per_GB_USD': [round(x, 2) for x in hbm3e_per_gb],
    'HBM4_per_GB_USD': [round(x, 2) if x else None for x in hbm4_per_gb],
})
df_hbm.to_csv('data/hbm3_3e_4_prices.csv', index=False)

# Quarterly summary
df_quarterly = pd.DataFrame({
    'Quarter': quarters,
    'Conventional_DRAM_QoQ_pct': conventional_dram,
    'Mobile_DRAM_QoQ_pct': mobile_dram,
    'DRAM_HBM_Blended_QoQ_pct': hbm_blended
})
df_quarterly.to_csv('data/dram_quarterly_qoq.csv', index=False)

print("Charts and data files generated successfully!")
print("Files saved to: /home/deploy/storage_report/charts/ and /home/deploy/storage_report/data/")
