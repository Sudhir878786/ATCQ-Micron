#!/usr/bin/env python3
"""
Script to run all three questions sequentially
"""

import os
import sys

def run_question1():
    """Run Question 1: Web Scraping"""
    print("\n" + "="*80)
    print("QUESTION 1: WEB SCRAPING")
    print("="*80)
    from src.question1.scraper import CarScraper
    
    scraper = CarScraper(base_path="Question1")
    df = scraper.scrape_all()
    
    os.makedirs("output", exist_ok=True)
    output_path = "output/question1_scraped_data.csv"
    df.to_csv(output_path, index=False)
    print(f"\n✓ Question 1 completed! Output saved to {output_path}")
    return df


def run_question2():
    """Run Question 2: Data Engineering"""
    print("\n" + "="*80)
    print("QUESTION 2: DATA ENGINEERING")
    print("="*80)
    from src.question2.data_engineering import DataEngineer
    
    engineer = DataEngineer(
        masterdb_path="Question2/MasterDB.csv",
        newdata_path="Question2/NewData.csv"
    )
    
    updated_df = engineer.save_updated_masterdb()
    print(f"\n✓ Question 2 completed! Output saved to output/MasterDB_updated.csv")
    return updated_df


def run_question3():
    """Run Question 3: Data Analytics"""
    print("\n" + "="*80)
    print("QUESTION 3: DATA ANALYTICS")
    print("="*80)
    from src.question3.data_analytics import CarDataAnalytics
    
    analytics = CarDataAnalytics(csv_path="Question3/masterdata.csv")
    analytics.load_data()
    analytics.parse_all_car_names()
    
    # Calculate statistics
    stats_df = analytics.calculate_statistics_by_make('Price')
    stats_df.to_csv('output/question3_statistics.csv', index=False)
    
    # Create visualizations
    analytics.create_visualizations()
    
    # Advanced analytics
    analytics.advanced_analytics()
    
    # Save parsed data
    analytics.df_parsed.to_csv('output/question3_parsed_data.csv', index=False)
    
    print(f"\n✓ Question 3 completed!")
    print("  - Parsed data: output/question3_parsed_data.csv")
    print("  - Statistics: output/question3_statistics.csv")
    print("  - Visualizations: output/question3_*.png")
    return analytics


def main():
    """Run all questions"""
    print("\n" + "="*80)
    print("ATCQ DATA ANALYTICS ASSIGNMENT")
    print("Running all questions...")
    print("="*80)
    
    try:
        # Question 1
        df1 = run_question1()
        
        # Question 2
        df2 = run_question2()
        
        # Question 3
        analytics = run_question3()
        
        print("\n" + "="*80)
        print("ALL QUESTIONS COMPLETED SUCCESSFULLY!")
        print("="*80)
        print("\nCheck the 'output' directory for all results.")
        print("\nTo view detailed results, open the Jupyter notebooks in the 'notebooks' directory.")
        
    except Exception as e:
        print(f"\n✗ Error occurred: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()


