# How to Run the ATCQ Data Analytics Project

Complete step-by-step guide to run all three questions.

## Prerequisites

- Python 3.7 or higher installed
- Terminal/Command Prompt access
- Project files in the working directory

## Step-by-Step Instructions

### Step 1: Navigate to Project Directory

### Step 2: Activate Virtual Environment

The virtual environment should already be created. Activate it:

**On Linux/Mac:**
```bash
source venv/bin/activate
```

**On Windows:**
```cmd
venv\Scripts\activate
```

If any packages are missing, install them:
```bash
pip install -r requirements.txt
```

### Step 3: Run the Project

You have **3 options** to run the project:

---

## Option 1: Run All Questions at Once

This runs all three questions sequentially in one command:

```bash
python run_all.py
```

**Expected Output:**
```
================================================================================
ATCQ DATA ANALYTICS ASSIGNMENT
Running all questions...
================================================================================

================================================================================
QUESTION 1: WEB SCRAPING
================================================================================
Found 18 HTML files to scrape
Scraping Question1/first.html...
...
✓ Question 1 completed! Output saved to output/question1_scraped_data.csv

================================================================================
QUESTION 2: DATA ENGINEERING
================================================================================
...
✓ Question 2 completed! Output saved to output/MasterDB_updated.csv

================================================================================
QUESTION 3: DATA ANALYTICS
================================================================================
...
✓ Question 3 completed!

================================================================================
ALL QUESTIONS COMPLETED SUCCESSFULLY!
================================================================================
```

---

## Option 2: Run Individual Questions

### Run Question 1 (Web Scraping)

```bash
python -m src.question1.scraper
```

Or using the module directly:
```bash
cd src/question1
python scraper.py
cd ../..
```

**Output:** `output/question1_scraped_data.csv`

---

### Run Question 2 (Data Engineering)

```bash
python -m src.question2.data_engineering
```

**Output:** `output/MasterDB_updated.csv`

---

### Run Question 3 (Data Analytics)

```bash
python -m src.question3.data_analytics
```

**Outputs:**
- `output/question3_parsed_data.csv`
- `output/question3_statistics.csv`
- `output/question3_visualizations_1.png`
- `output/question3_visualizations_2.png`
- `output/question3_correlation_matrix.png`
- `output/question3_clustering.png`

---

## Option 3: Use Jupyter Notebooks (Interactive)

### Start Jupyter Notebook

```bash
jupyter notebook
```

This will open Jupyter in your web browser.

### Run Notebooks:
1. Navigate to `notebooks/` folder
2. Open `Question1_Web_Scraping.ipynb`
3. Run all cells (Cell → Run All)
4. Repeat for:
   - `Question2_Data_Engineering.ipynb`
   - `Question3_Data_Analytics.ipynb`

---

## Verification: Check Output Files

After running, verify all output files were created:

```bash
ls -lh output/
```

**Expected files:**
```
output/
├── MasterDB_updated.csv               # Question 2 output
├── question1_scraped_data.csv        # Question 1 output
├── question3_parsed_data.csv         # Question 3 parsed data
├── question3_statistics.csv          # Question 3 statistics
├── question3_visualizations_1.png     # Visualizations
├── question3_visualizations_2.png
├── question3_correlation_matrix.png
└── question3_clustering.png
```

---