# 🛒 FreshMart Supermarkets | Business Data Analysis

## 📌 Project Overview

This project focuses on investigating declining average basket value at FreshMart Supermarkets, a fictional grocery retail chain operating 42 stores across Gauteng, Western Cape and KwaZulu-Natal.

The business has experienced an increase in customer footfall of approximately 6% year-on-year, while revenue has remained relatively flat.

The Head of Retail Operations wants to understand why customers may be spending less per visit, where the decline is happening and what actions the business can take to improve sales performance.

As a Business Analyst, the objective of this project is to use Python and data analytics to investigate the problem, identify potential root causes and provide practical, data-driven recommendations.

## 🎯 Business Objectives

The main objectives of this project are to:

- Investigate whether average basket value is declining.
- Analyse monthly sales and transaction trends.
- Identify changes in the number of items purchased per transaction.
- Compare average basket value across different store formats.
- Analyse customer purchasing behaviour across provinces.
- Compare loyalty and non-loyalty customer spending.
- Investigate the impact of nearby competitors on store performance.
- Analyse the relationship between stockouts and basket value.
- Identify possible reasons behind declining customer spending.
- Provide actionable recommendations to improve business performance.

## 📂 Dataset Description

The project uses three datasets covering FreshMart's retail operations during the 2025 calendar year.

| Dataset | Description |
|---|---|
| Transactions | Contains approximately 64,000 till transactions, including basket value, number of items, customer information and payment methods. |
| Stores | Contains information about all 42 stores, including province, store format, floor area and competitor activity. |
| Stockouts | Contains recorded stockout events, affected stores, product categories and stockout duration. |

### Key Dataset Columns

**Transactions**
- transaction_id
- store_id
- transaction_date
- day_of_week
- customer_id
- is_loyalty_member
- num_items
- basket_value_zar
- payment_method

**Stores**
- store_id
- store_name
- province
- store_format
- floor_area_sqm
- opened_year
- region_manager
- has_nearby_competitor

**Stockouts**
- stockout_id
- store_id
- date
- category
- duration_hours

## 🛠️ Tools and Technologies

The following tools and technologies are used in this project:

- **Python:** Main programming language for data analysis.
- **Pandas:** Data cleaning, manipulation and analysis.
- **NumPy:** Numerical calculations and statistical operations.
- **Matplotlib:** Creating charts and visualisations.
- **Seaborn:** Statistical data visualisation.
- **Jupyter Notebook:** Interactive data analysis and documentation.
- **GitHub:** Project documentation and version control.

## 🔍 Project Methodology

### 1. Data Understanding and Exploration

- Import and explore the datasets.
- Examine the number of rows and columns.
- Understand the structure of each dataset.
- Identify data types and relationships between tables.
- Understand the business problem and define measurable KPIs.

### 2. Data Cleaning and Preparation

Using Python and Pandas:

- Identify missing values.
- Check for duplicate transactions.
- Investigate incorrect or unusual values.
- Convert date columns into appropriate date formats.
- Check consistency across datasets.
- Handle missing customer IDs for non-loyalty customers.
- Merge Transactions, Stores and Stockouts where appropriate.
- Create additional analytical columns.

### 3. Exploratory Data Analysis (EDA)

Explore the dataset to identify:

- Monthly sales trends.
- Transaction volume.
- Average basket value.
- Average number of items per basket.
- Customer purchasing patterns.
- Differences across provinces and store formats.
- Potential relationships between stockouts and sales performance.

## 📊 Key Business Questions

The analysis focuses on the following areas:

**1. Basket Performance Analysis**

- Is average basket value actually declining?
- How much has basket value changed?
- Are customers purchasing fewer items per visit?
- Is the decline affecting all stores?

**2. Sales Trend Analysis**

- How does monthly revenue change throughout the year?
- Are there seasonal purchasing patterns?
- How do transaction volumes compare between the first and second half of the year?

**3. Customer Segmentation**

- Do loyalty members spend more than non-loyalty customers?
- Are purchasing behaviours changing?
- Which customer groups contribute the most to basket value?

**4. Store Performance Analysis**

- Which provinces have the strongest basket performance?
- Do Large, Medium and Express stores perform differently?
- Are some stores experiencing larger declines than others?

**5. Competitor Analysis**

- Are stores with nearby discount competitors experiencing lower basket values?
- How does performance change before and after competitor openings?
- Are stores without nearby competitors performing differently?

**6. Stockout Analysis**

- Do stockouts affect average basket value?
- Are longer stockout durations associated with smaller baskets?
- Which stores or categories experience the greatest operational challenges?

## 📈 Data Visualisation

The project uses Matplotlib and Seaborn to create visualisations such as:

- Monthly revenue trend line charts.
- Average basket value comparisons.
- Transaction volume charts.
- Store format performance comparisons.
- Province-level sales analysis.
- Loyalty versus non-loyalty customer comparisons.
- Basket size distribution charts.
- Competitor impact analysis.
- Stockout performance analysis.

## 📌 Key Performance Indicators (KPIs)

The following KPIs are used to measure business performance:

| KPI | Description |
|---|---|
| Total Revenue | Total value of sampled transactions |
| Total Transactions | Number of recorded transactions |
| Average Basket Value | Average rand value per transaction |
| Average Items per Basket | Average number of items purchased per transaction |
| Average Transaction Value | Revenue divided by transaction count |
| Transaction Growth | Percentage change in transaction volume |
| Basket Value Change | Percentage change in average basket value |

## 💡 Expected Business Insights

The analysis aims to identify:

- Where declining basket values are concentrated.
- Whether customers are purchasing fewer items or cheaper products.
- Which store formats and provinces need attention.
- Whether competitor activity influences customer spending.
- Whether product availability affects purchasing behaviour.
- Which operational improvements could increase basket value.

## 🚀 Business Recommendations

The final recommendations will be based on the findings from the Python analysis.

The recommendations will focus on:

1. **Improving Basket Value:** Identifying opportunities to encourage customers to purchase more items per visit.
2. **Improving Product Availability:** Addressing stockout challenges that may affect customer purchasing behaviour.
3. **Strengthening Store Performance:** Developing targeted strategies for stores and regions experiencing declining basket values.

## 📁 Project Structure

```text
FreshMart-Business-Analysis/
│
├── data/
│   ├── Transactions.csv
│   ├── Stores.csv
│   └── Stockouts.csv
│
├── notebooks/
│   └── FreshMart_Analysis.ipynb
│
├── visuals/
│   └── charts/
│
├── report/
│   └── Business_Analysis_Report.pdf
│
├── presentation/
│   └── FreshMart_Presentation.pptx
│
└── README.md
```

## 📝 Conclusion

This project demonstrates how Python and business analytics can be used to investigate retail performance and understand customer purchasing behaviour.

Through data cleaning, exploratory data analysis, segmentation and visualisation, the project aims to identify the factors contributing to declining basket value and provide FreshMart Supermarkets with practical recommendations to improve business performance.

## 👩‍💻 Author

**Data Analytics Portfolio Project**

BrightLearn | Business Analysis & Data-Driven Decision Making

This project forms part of my Data Analytics learning journey, demonstrating my skills in Python, data cleaning, exploratory data analysis, data visualisation and business problem-solving.
