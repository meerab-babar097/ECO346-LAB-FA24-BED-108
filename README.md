# ECO346 Lab Exam (Fall 2026)

**Name:** Meerab Babar  
**Registration Number:** FA24-BED-108  
**Course:** ECO346 – Data Visualization  
**Programming Language:** Python

## Assignment Overview

This repository contains my solutions for Part II of the ECO346 Lab Exam (Fall 2026).

My assigned values were calculated using the registration number 108.

- **Focus country:** Lao PDR (LAO)
- **Focus district:** Kech/Turbat (District Code: 412)
- **World map projection:** Robinson (W2)
- **District analysis:** Unweighted estimates (D3)

## Repository Structure

```text
ECO346-LAB-FA24-BED-108/
│
├── code/
│   ├── w2_robinson.py
│   └── d3_unweighted.py
│
├── figures/
│   ├── w2_robinson_vs_equal_earth.svg
│   └── d3_weighted_vs_unweighted.svg
│
├── requirements.txt
└── README.md
```

## Requirements and Setup

Install the required Python packages:

```bash
python -m pip install -r requirements.txt
```

Run the scripts from the main repository folder:

```bash
python code/w2_robinson.py
python code/d3_unweighted.py
```

The scripts use the course-provided datasets and save the generated figures in the `figures/` folder.

---

## Question 13 – World Map Projection Comparison (W2)

This question compares the Equal Earth and Robinson projections using 2023 World Bank personal remittance data.

The Equal Earth projection (EPSG:8857) is an equal-area projection, while Robinson (ESRI:54030) is a compromise projection that reduces overall distortion but does not preserve area exactly. Both maps use the same data, colour palette, and classification limits to make the comparison consistent. Antarctica is excluded from the continental area calculations.

**Related Chapter 7 concept:** Section 7.3 – Projections and Coordinate Reference Systems.

### Figure

![Robinson vs Equal Earth](figures/w2_robinson_vs_equal_earth.svg)

*Figure 1: Comparison of Equal Earth and Robinson projections for 2023 personal remittances as a percentage of GDP.*

### Results

| Continent | Equal Earth (%) | Robinson (%) |
|---|---:|---:|
| Africa | 22.2 | 19.2 |
| Asia | 23.1 | 21.9 |
| Europe | 17.1 | 20.7 |
| North America | 18.1 | 20.9 |
| Oceania | 6.3 | 5.7 |
| South America | 13.2 | 11.5 |

**Focus country – Lao PDR**

- Area ratio (Robinson / Equal Earth): **0.85**
- Remittances in 2023: **1.8127% of GDP**

### Prediction and Comparison

I correctly predicted that Africa's share would fall and Laos would appear smaller in Robinson than in Equal Earth. Africa's share decreased from 22.2% to 19.2%, and Laos' area ratio was 0.85. However, Europe's share increased more than I expected, reaching 20.7%. Russia's large high-latitude area contributes to Europe's increase. Robinson reduces some distortions compared with Mercator but is still not an equal-area projection.

**Related concept:** Map projection distortion and the trade-offs between different map projections.

---

## Question 14 – Weighted vs Unweighted District Analysis (D3)

This question compares weighted and unweighted household remittance estimates across Pakistan's districts using PSLM 2019–20 data.

Five Fisher–Jenks classes are used for each map. Both maps use the same colour palette and Albers Equal Area Conic projection to ensure a consistent comparison. Unsurveyed areas are shown in grey, and districts with fewer than 50 surveyed households are highlighted. Comparing weighted and unweighted estimates helps show how survey weights affect the distribution of remittance estimates across districts.

Related Chapter 7 concepts: Section 7.6 – Classification Schemes, and Section 7.7 – Rates, Counts, and Small Numbers.

### Figure

![Weighted vs Unweighted District Maps](figures/d3_weighted_vs_unweighted.svg)

*Figure 2: Comparison of weighted and unweighted foreign remittance shares across Pakistan's districts.*

### Results

| Measure | Weighted | Unweighted |
|---|---:|---:|
| Class 1 upper limit (%) | 2.746 | 3.261 |
| Class 2 upper limit (%) | 8.390 | 8.511 |
| Class 3 upper limit (%) | 15.844 | 17.308 |
| Class 4 upper limit (%) | 25.892 | 28.824 |
| Class 5 upper limit (%) | 37.683 | 42.529 |
| Class 1 districts | 71 | 76 |
| Class 2 districts | 28 | 23 |
| Class 3 districts | 16 | 17 |
| Class 4 districts | 6 | 7 |
| Class 5 districts | 5 | 3 |
| Zero-share districts | 43 | 43 |

**Focus district – Kech/Turbat**

- Unweighted remittance share: **0.0%**
- Fisher–Jenks class: **1**
- Surveyed households: **89**

### Prediction and Comparison

I correctly predicted that Kech/Turbat would remain at 0.0% and in class 1, and that the number of zero-share districts would remain 43. However, I did not anticipate how much the Fisher–Jenks breaks would change. The first class increased from 71 to 76 districts, while the highest upper limit increased from 37.683% to 42.529%. Without weights, every sampled household contributes equally to the calculation.

Related concept: Survey weights and their influence on statistical estimates and classification.

# Conclusion

This lab exam demonstrates how map projections can affect the visual representation of geographic areas and how survey weights can influence district-level statistical estimates and map classifications. The analysis also highlights the importance of understanding data limitations, sample sizes, and geographical representation.
