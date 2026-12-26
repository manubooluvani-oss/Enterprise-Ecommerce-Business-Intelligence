# Enterprise E-Commerce Business Intelligence & Revenue Analytics — Final Report

> **Scope Note**: All findings below analyze the historical **Olist Brazilian E-Commerce** dataset covering **September 2016 through October 2018** (`2016-09-04` to `2018-10-17`) and do not represent current market conditions.

---

## 1. Executive Summary (Delivered Orders)

| KPI | Value |
| :--- | ---: |
| **Total Orders (All Statuses)** | 99,441 |
| **Delivered Orders** | 96,478 |
| **Unique Delivered Customers** | 93,358 |
| **Product GMV (BRL)** | R\$ 13,221,498.11 |
| **Total Freight (BRL)** | R\$ 2,198,275.64 |
| **Total Revenue (BRL)** | R\$ 15,419,773.75 |
| **Average Order Value (AOV)** | R\$ 159.83 |
| **Average Delivery Time** | 12.56 days |
| **Late Delivery Rate** | 8.11% |
| **Average Review Score** | 4.16 / 5.00 |

---

## 2. Revenue Growth & Seasonality (2016–2018)
- Monthly delivered revenue scaled rapidly through 2017 and peaked in **November 2017** at **R\$ 1,153,364.20** across **7,289 delivered orders** (Black Friday surge).
- Monthly revenue remained consistently near or above **R\$ 1.0M/month** from **January 2018 through July 2018** (ranging from R\$ 966,168.41 in `2018-02` to R\$ 1,132,878.93 in `2018-04`).
- Chart: [01_monthly_revenue_orders.png](../visualizations/01_monthly_revenue_orders.png)

---

## 3. Top Product Categories
The top 5 English-translated categories accounted for **R\$ 6,052,612.59** (39.3% of total delivered revenue):

1. **health_beauty**: R\$ 1,412,089.53 (9,465 items)
2. **watches_gifts**: R\$ 1,264,333.12 (5,859 items)
3. **bed_bath_table**: R\$ 1,225,209.26 (10,953 items)
4. **sports_leisure**: R\$ 1,118,256.91 (8,431 items)
5. **computers_accessories**: R\$ 1,032,723.77 (7,644 items)

- Chart: [02_top_10_categories_revenue.png](../visualizations/02_top_10_categories_revenue.png)

---

## 4. Payment Methods & Installments
- **Credit card** dominated transaction volume and value: **76,795 payments** totaling **R\$ 12,542,084.19** with an average of **3.51 installments**.
- **Boleto** ranked second with **19,784 payments** totaling **R\$ 2,869,361.27**, followed by **voucher** (**5,775** payments, **R\$ 379,436.87**) and **debit_card** (**1,529** payments, **R\$ 217,989.79**).
- Chart: [03_payment_methods_breakdown.png](../visualizations/03_payment_methods_breakdown.png)

---

## 5. Geographic Concentration
Demand is heavily concentrated in Southeast Brazil, with the top 3 states generating **R\$ 9,643,996.39** (62.5% of delivered revenue):
- **SP (São Paulo)**: 40,501 delivered orders | R\$ 5,769,703.15
- **RJ (Rio de Janeiro)**: 12,350 delivered orders | R\$ 2,055,401.57
- **MG (Minas Gerais)**: 11,354 delivered orders | R\$ 1,818,891.67
- Chart: [04_top_10_states_revenue.png](../visualizations/04_top_10_states_revenue.png)

---

## 6. Logistics Performance vs. Customer Satisfaction
Delivery timeliness is the single clearest operational driver of review ratings:
- **On Time / Early** (88,653 reviews): **4.29** average review score, **10.88 days** average delivery time.
- **Late** (7,700 reviews): **2.57** average review score (**-1.72 points**), **31.39 days** average delivery time.
- Chart: [05_delivery_timeliness_vs_reviews.png](../visualizations/05_delivery_timeliness_vs_reviews.png)

---

## 7. Customer Segmentation (K-Means RFM)
Standardized Recency, Frequency, and Monetary clustering (`n_clusters=4`) across **93,358** unique delivered customers produced four segments:

| Segment | Customers | Avg Recency (Days) | Avg Frequency | Avg Spend (BRL) | Total Revenue (BRL) |
| :--- | ---: | ---: | ---: | ---: | ---: |
| **Recent Regulars** | 50,642 | 128.07 | 1.00 | 134.33 | 6,802,977.28 |
| **At-Risk / Dormant** | 37,526 | 387.41 | 1.00 | 133.43 | 5,007,083.79 |
| **High-Value Buyers** | 2,418 | 239.40 | 1.01 | 1,160.83 | 2,806,888.71 |
| **Repeat Loyalists** | 2,772 | 220.44 | 2.11 | 289.62 | 802,823.97 |

- Only **2,772** customers (~3.0%) fall into the multi-order **Repeat Loyalists** cluster, showing a major retention opportunity among single-purchase **Recent Regulars** and **High-Value Buyers**.
- Chart: [06_rfm_customer_segments.png](../visualizations/06_rfm_customer_segments.png)

---

## 8. Recommendations
1. **Protect Delivery SLAs**: Reducing the 8.11% late-delivery rate (where average delivery exceeds 31 days and scores drop to 2.57) is the highest-leverage lever to improve marketplace ratings.
2. **Convert One-Time Buyers into Repeat Customers**: Target `Recent Regulars` (50,642 customers) and `High-Value Buyers` (R\$ 1,160.83 average spend) with post-purchase retention campaigns within 30–60 days.
3. **Expand Credit Card Installment Promotions**: Leverage the 3.51 average installment behavior in high-ticket categories (`watches_gifts`, `computers_accessories`, `health_beauty`).
