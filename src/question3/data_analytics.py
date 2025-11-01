"""
Question 3: Data Analytics Module
Parse car names, build statistical models, and create visualizations
"""

import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
from typing import Dict, Tuple
import re
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')


class CarDataAnalytics:
    """Analytics module for car data"""
    
    def __init__(self, csv_path: str):
        self.csv_path = csv_path
        self.df = None
        self.df_parsed = None
    
    def load_data(self) -> pd.DataFrame:
        """Load the CSV file"""
        print(f"Loading data from {self.csv_path}...")
        self.df = pd.read_csv(self.csv_path)
        print(f"Loaded {len(self.df)} records")
        return self.df
    
    def parse_car_name(self, car_name: str) -> Dict[str, str]:
        """Parse Car Name to extract Make, Model, and COE End Date"""
        if pd.isna(car_name) or not isinstance(car_name, str):
            return {'make': None, 'model': None, 'coe_end_date': None}
        
        car_name = car_name.strip()
        result = {'make': None, 'model': None, 'coe_end_date': None}
        
        # Extract COE End Date (pattern: "COE till MM/YYYY" or "COE till DD/MM/YYYY")
        coe_patterns = [
            r'COE till (\d{2}/\d{4})',  # MM/YYYY
            r'COE till (\d{1,2}/\d{2}/\d{4})',  # DD/MM/YYYY
            r'\(COE till ([^)]+)\)',  # Any format in parentheses
        ]
        
        for pattern in coe_patterns:
            match = re.search(pattern, car_name, re.IGNORECASE)
            if match:
                result['coe_end_date'] = match.group(1)
                # Remove COE part from car name for further parsing
                car_name = re.sub(r'\(COE till [^)]+\)', '', car_name, flags=re.IGNORECASE)
                car_name = re.sub(r'COE till \d+/\d+', '', car_name, flags=re.IGNORECASE)
                break
        
        # Remove "New X-yr COE" patterns
        car_name = re.sub(r'\(New \d+-yr COE\)', '', car_name, flags=re.IGNORECASE)
        car_name = car_name.strip()
        
        # Extract Make (typically first word)
        # Common car makes
        makes = ['Toyota', 'Honda', 'Mazda', 'Hyundai', 'Kia', 'Mitsubishi', 
                 'Subaru', 'Volkswagen', 'Chevrolet', 'BMW', 'Mercedes', 'Audi',
                 'Nissan', 'Ford', 'Lexus', 'Infiniti', 'Suzuki', 'Isuzu']
        
        words = car_name.split()
        if words:
            # Check if first word is a known make
            potential_make = words[0]
            for make in makes:
                if potential_make.lower().startswith(make.lower()):
                    result['make'] = make
                    # Model is everything after the make
                    model_parts = car_name.replace(potential_make, '', 1).strip()
                    result['model'] = model_parts if model_parts else None
                    break
            
            # If no match found, use first word as make
            if result['make'] is None:
                result['make'] = words[0]
                if len(words) > 1:
                    result['model'] = ' '.join(words[1:])
        
        return result
    
    def parse_all_car_names(self) -> pd.DataFrame:
        """Parse all car names in the dataset"""
        if self.df is None:
            self.load_data()
        
        print("Parsing car names...")
        parsed_data = []
        
        for idx, row in self.df.iterrows():
            car_name = row.get('Car Name', '')
            parsed = self.parse_car_name(car_name)
            parsed_data.append(parsed)
        
        # Create DataFrame with parsed data
        parsed_df = pd.DataFrame(parsed_data)
        
        # Add to original dataframe
        self.df_parsed = self.df.copy()
        self.df_parsed['Car_Make'] = parsed_df['make']
        self.df_parsed['Car_Model_Name'] = parsed_df['model']
        self.df_parsed['COE_End_Date'] = parsed_df['coe_end_date']
        
        print(f"Parsed {len(parsed_df)} car names")
        print(f"\nCar Make distribution:")
        print(self.df_parsed['Car_Make'].value_counts())
        
        return self.df_parsed
    
    def clean_numeric_column(self, series: pd.Series) -> pd.Series:
        """Clean numeric column, removing $, commas, and converting to float"""
        def clean_value(val):
            if pd.isna(val) or val == '':
                return np.nan
            val_str = str(val).strip()
            if val_str.upper() in ['N.A', 'NA', 'N/A', 'NAN', 'NONE']:
                return np.nan
            # Remove $, commas, and extract number
            val_str = re.sub(r'[$,]', '', val_str)
            # Extract first number found
            match = re.search(r'\d+\.?\d*', val_str)
            if match:
                try:
                    return float(match.group())
                except:
                    return np.nan
            return np.nan
        
        return series.apply(clean_value)
    
    def calculate_statistics_by_make(self, column: str = 'Price') -> pd.DataFrame:
        """Calculate statistics (Mean, Median, Mode, ±3 Sigma) for each car make"""
        if self.df_parsed is None:
            self.parse_all_car_names()
        
        print(f"\nCalculating statistics for {column} by car make...")
        
        # Clean the numeric column
        numeric_col = self.clean_numeric_column(self.df_parsed[column])
        self.df_parsed[f'{column}_numeric'] = numeric_col
        
        stats_list = []
        
        for make in self.df_parsed['Car_Make'].dropna().unique():
            make_data = self.df_parsed[self.df_parsed['Car_Make'] == make]
            make_values = make_data[f'{column}_numeric'].dropna()
            
            if len(make_values) == 0:
                continue
            
            stat_dict = {
                'Car_Make': make,
                'Count': len(make_values),
                'Mean': make_values.mean(),
                'Median': make_values.median(),
            }
            
            # Mode (most frequent value)
            try:
                mode_result = stats.mode(make_values, keepdims=True)
                stat_dict['Mode'] = mode_result.mode[0] if len(mode_result.mode) > 0 else np.nan
            except:
                stat_dict['Mode'] = make_values.mode()[0] if len(make_values.mode()) > 0 else np.nan
            
            # Standard deviation and ±3 sigma
            std_dev = make_values.std()
            mean_val = make_values.mean()
            stat_dict['Std_Dev'] = std_dev
            stat_dict['Minus_3_Sigma'] = mean_val - 3 * std_dev
            stat_dict['Plus_3_Sigma'] = mean_val + 3 * std_dev
            
            stats_list.append(stat_dict)
        
        stats_df = pd.DataFrame(stats_list)
        stats_df = stats_df.sort_values('Car_Make')
        
        print("\nStatistics by Car Make:")
        print(stats_df.to_string(index=False))
        
        return stats_df
    
    def create_visualizations(self, output_dir: str = "output"):
        """Create various visualizations for data insights"""
        if self.df_parsed is None:
            self.parse_all_car_names()
        
        os.makedirs(output_dir, exist_ok=True)
        
        # Set style
        sns.set_style("whitegrid")
        plt.rcParams['figure.figsize'] = (12, 8)
        
        # 1. Price distribution by car make
        plt.figure(figsize=(14, 8))
        price_numeric = self.clean_numeric_column(self.df_parsed['Price'])
        self.df_parsed['Price_numeric'] = price_numeric
        
        # Box plot
        makes_with_data = self.df_parsed[self.df_parsed['Price_numeric'].notna()]['Car_Make'].unique()
        filtered_df = self.df_parsed[
            (self.df_parsed['Car_Make'].isin(makes_with_data)) & 
            (self.df_parsed['Price_numeric'].notna())
        ]
        
        plt.subplot(2, 2, 1)
        sns.boxplot(data=filtered_df, x='Car_Make', y='Price_numeric')
        plt.title('Price Distribution by Car Make', fontsize=14, fontweight='bold')
        plt.xlabel('Car Make')
        plt.ylabel('Price (SGD)')
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()
        
        # 2. Count of cars by make
        plt.subplot(2, 2, 2)
        make_counts = self.df_parsed['Car_Make'].value_counts()
        make_counts.plot(kind='bar')
        plt.title('Number of Cars by Make', fontsize=14, fontweight='bold')
        plt.xlabel('Car Make')
        plt.ylabel('Count')
        plt.xticks(rotation=45, ha='right')
        
        # 3. Average price by make
        plt.subplot(2, 2, 3)
        avg_price = filtered_df.groupby('Car_Make')['Price_numeric'].mean().sort_values(ascending=False)
        avg_price.plot(kind='bar', color='steelblue')
        plt.title('Average Price by Car Make', fontsize=14, fontweight='bold')
        plt.xlabel('Car Make')
        plt.ylabel('Average Price (SGD)')
        plt.xticks(rotation=45, ha='right')
        
        # 4. Price vs Mileage scatter
        plt.subplot(2, 2, 4)
        mileage_clean = self.clean_numeric_column(self.df_parsed['Mileage'])
        self.df_parsed['Mileage_numeric'] = mileage_clean
        
        scatter_df = self.df_parsed[
            (self.df_parsed['Price_numeric'].notna()) & 
            (self.df_parsed['Mileage_numeric'].notna())
        ]
        
        if len(scatter_df) > 0:
            plt.scatter(scatter_df['Mileage_numeric'], scatter_df['Price_numeric'], alpha=0.6)
            plt.title('Price vs Mileage', fontsize=14, fontweight='bold')
            plt.xlabel('Mileage (km)')
            plt.ylabel('Price (SGD)')
        
        plt.tight_layout()
        plt.savefig(f'{output_dir}/question3_visualizations_1.png', dpi=300, bbox_inches='tight')
        print(f"\nSaved visualization 1 to {output_dir}/question3_visualizations_1.png")
        plt.close()
        
        # Additional visualizations
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        
        # 5. Transmission distribution
        axes[0, 0].pie(
            self.df_parsed['Transmission'].value_counts(),
            labels=self.df_parsed['Transmission'].value_counts().index,
            autopct='%1.1f%%',
            startangle=90
        )
        axes[0, 0].set_title('Transmission Type Distribution', fontsize=14, fontweight='bold')
        
        # 6. Manufactured year distribution
        year_data = self.df_parsed['Manufactured'].dropna()
        axes[0, 1].hist(year_data, bins=20, edgecolor='black', alpha=0.7)
        axes[0, 1].set_title('Manufacturing Year Distribution', fontsize=14, fontweight='bold')
        axes[0, 1].set_xlabel('Year')
        axes[0, 1].set_ylabel('Frequency')
        
        # 7. Price distribution histogram
        price_data = filtered_df['Price_numeric'].dropna()
        axes[1, 0].hist(price_data, bins=30, edgecolor='black', alpha=0.7, color='skyblue')
        axes[1, 0].set_title('Price Distribution', fontsize=14, fontweight='bold')
        axes[1, 0].set_xlabel('Price (SGD)')
        axes[1, 0].set_ylabel('Frequency')
        
        # 8. Number of owners distribution
        owners_series = self.df_parsed['No. of Owners'].copy()
        def clean_owners(val):
            if pd.isna(val):
                return np.nan
            val_str = str(val).strip()
            # Extract number from strings like "More than 6"
            match = re.search(r'\d+', val_str)
            if match:
                return int(match.group())
            return np.nan
        owners_data = owners_series.apply(clean_owners).dropna()
        if len(owners_data) > 0:
            max_owners = int(owners_data.max()) if owners_data.max() < 20 else 20
            axes[1, 1].hist(owners_data, bins=range(0, max_owners+2), 
                           edgecolor='black', alpha=0.7, color='coral')
            axes[1, 1].set_title('Number of Owners Distribution', fontsize=14, fontweight='bold')
            axes[1, 1].set_xlabel('Number of Owners')
            axes[1, 1].set_ylabel('Frequency')
        
        plt.tight_layout()
        plt.savefig(f'{output_dir}/question3_visualizations_2.png', dpi=300, bbox_inches='tight')
        print(f"Saved visualization 2 to {output_dir}/question3_visualizations_2.png")
        plt.close()
    
    def advanced_analytics(self, output_dir: str = "output"):
        """Perform advanced analytics using machine learning algorithms"""
        if self.df_parsed is None:
            self.parse_all_car_names()
        
        os.makedirs(output_dir, exist_ok=True)
        
        print("\n=== Advanced Analytics ===")
        
        # Prepare data
        price_numeric = self.clean_numeric_column(self.df_parsed['Price'])
        mileage_numeric = self.clean_numeric_column(self.df_parsed['Mileage'])
        year_numeric = pd.to_numeric(self.df_parsed['Manufactured'], errors='coerce')
        
        # Clean owners column - handle text values like "More than 6"
        owners_series = self.df_parsed['No. of Owners'].copy()
        def clean_owners(val):
            if pd.isna(val):
                return np.nan
            val_str = str(val).strip()
            # Extract number from strings like "More than 6"
            match = re.search(r'\d+', val_str)
            if match:
                return int(match.group())
            return np.nan
        owners_numeric = owners_series.apply(clean_owners)
        
        # Create analysis dataframe
        analysis_df = pd.DataFrame({
            'Price': price_numeric,
            'Mileage': mileage_numeric,
            'Year': year_numeric,
            'Make': self.df_parsed['Car_Make'],
            'Transmission': self.df_parsed['Transmission'],
            'Owners': owners_numeric
        }).dropna(subset=['Price'])
        
        print(f"\nAnalysis dataset: {len(analysis_df)} records")
        
        # 1. Correlation analysis
        numeric_cols = ['Price', 'Mileage', 'Year', 'Owners']
        correlation_matrix = analysis_df[numeric_cols].corr()
        
        plt.figure(figsize=(10, 8))
        sns.heatmap(correlation_matrix, annot=True, cmap='coolwarm', center=0,
                    square=True, linewidths=1, cbar_kws={"shrink": 0.8})
        plt.title('Correlation Matrix of Numeric Features', fontsize=16, fontweight='bold')
        plt.tight_layout()
        plt.savefig(f'{output_dir}/question3_correlation_matrix.png', dpi=300, bbox_inches='tight')
        print(f"Saved correlation matrix to {output_dir}/question3_correlation_matrix.png")
        plt.close()
        
        # 2. Price prediction model insights
        from sklearn.linear_model import LinearRegression
        from sklearn.model_selection import train_test_split
        from sklearn.metrics import r2_score, mean_absolute_error
        
        # Prepare features
        X = analysis_df[['Mileage', 'Year', 'Owners']].fillna(0)
        y = analysis_df['Price']
        
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        model = LinearRegression()
        model.fit(X_train, y_train)
        
        y_pred = model.predict(X_test)
        r2 = r2_score(y_test, y_pred)
        mae = mean_absolute_error(y_test, y_pred)
        
        print(f"\nLinear Regression Model Performance:")
        print(f"R² Score: {r2:.4f}")
        print(f"Mean Absolute Error: ${mae:,.2f}")
        print(f"\nFeature Coefficients:")
        for i, feature in enumerate(['Mileage', 'Year', 'Owners']):
            print(f"  {feature}: {model.coef_[i]:.2f}")
        
        # 3. Clustering analysis (if scikit-learn available)
        try:
            from sklearn.cluster import KMeans
            from sklearn.preprocessing import StandardScaler
            
            # Prepare data for clustering
            cluster_data = analysis_df[['Price', 'Mileage', 'Year']].dropna()
            scaler = StandardScaler()
            cluster_scaled = scaler.fit_transform(cluster_data)
            
            # K-means clustering
            kmeans = KMeans(n_clusters=4, random_state=42, n_init=10)
            cluster_labels = kmeans.fit_predict(cluster_scaled)
            
            cluster_data['Cluster'] = cluster_labels
            
            plt.figure(figsize=(12, 8))
            scatter = plt.scatter(cluster_data['Mileage'], cluster_data['Price'], 
                                 c=cluster_labels, cmap='viridis', alpha=0.6)
            plt.colorbar(scatter)
            plt.xlabel('Mileage (km)')
            plt.ylabel('Price (SGD)')
            plt.title('Car Clustering by Price, Mileage, and Year', fontsize=16, fontweight='bold')
            plt.tight_layout()
            plt.savefig(f'{output_dir}/question3_clustering.png', dpi=300, bbox_inches='tight')
            print(f"Saved clustering visualization to {output_dir}/question3_clustering.png")
            plt.close()
            
            print(f"\nCluster analysis: {len(set(cluster_labels))} clusters identified")
            
        except Exception as e:
            print(f"Clustering analysis skipped: {e}")
        
        return analysis_df


def main():
    """Main function"""
    import os
    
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
    print("\nParsed data saved to output/question3_parsed_data.csv")
    
    return analytics


if __name__ == "__main__":
    main()

