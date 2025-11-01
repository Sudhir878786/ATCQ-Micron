"""
Question 2: Data Engineering Module
Merges and updates CSV files according to business rules
"""

import pandas as pd
import numpy as np
from typing import Tuple
import os


class DataEngineer:
    """Data engineering operations for MasterDB and NewData"""
    
    def __init__(self, masterdb_path: str, newdata_path: str):
        self.masterdb_path = masterdb_path
        self.newdata_path = newdata_path
        self.masterdb = None
        self.newdata = None
    
    def read_data(self) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """Read both CSV files"""
        print(f"Reading {self.masterdb_path}...")
        self.masterdb = pd.read_csv(self.masterdb_path)
        
        print(f"Reading {self.newdata_path}...")
        self.newdata = pd.read_csv(self.newdata_path)
        
        print(f"MasterDB shape: {self.masterdb.shape}")
        print(f"NewData shape: {self.newdata.shape}")
        
        return self.masterdb, self.newdata
    
    def clean_price_coe(self, value: str) -> bool:
        """Check if Price/COE has valid value (not N.A or empty)"""
        if pd.isna(value) or value == '':
            return False
        value_str = str(value).strip().upper()
        if value_str in ['N.A', 'NA', 'N/A', 'NAN', 'NONE', '']:
            return False
        return True
    
    def find_matching_rows(self, new_row: pd.Series, master_df: pd.DataFrame) -> pd.Series:
        """Find matching row in master DB based on car name and key attributes"""
        # Use car name as primary key for matching
        if 'Car Name' in new_row and 'Car Name' in master_df.columns:
            matches = master_df[master_df['Car Name'] == new_row['Car Name']]
            if len(matches) > 0:
                # If multiple matches, try to match on additional fields
                if len(matches) > 1:
                    # Try matching on Manufactured year, Engine Cap, etc.
                    for idx, match in matches.iterrows():
                        if (pd.notna(new_row.get('Manufactured')) and 
                            pd.notna(match.get('Manufactured')) and
                            new_row.get('Manufactured') == match.get('Manufactured')):
                            return match
                return matches.iloc[0]
        return pd.Series(dtype=object)
    
    def process_new_rows(self) -> pd.DataFrame:
        """Process new rows from NewData that should be appended"""
        if self.newdata is None or self.masterdb is None:
            raise ValueError("Data not loaded. Call read_data() first.")
        
        new_rows_to_append = []
        
        for idx, new_row in self.newdata.iterrows():
            # Check conditions for appending
            status = str(new_row.get('Status', '')).strip()
            price = new_row.get('Price', '')
            coe = new_row.get('COE', '')
            
            # Only append if Status is Available and both Price and COE have values
            if (status.upper() == 'AVAILABLE' or status.upper() == 'AVAIALBLE' or 
                status.upper() == 'AVAIL'):
                if self.clean_price_coe(price) and self.clean_price_coe(coe):
                    # Check if this row already exists in MasterDB
                    matching_row = self.find_matching_rows(new_row, self.masterdb)
                    if matching_row.empty:
                        # This is a new row, append it
                        new_rows_to_append.append(new_row.to_dict())
                        print(f"New row to append: {new_row.get('Car Name', 'Unknown')}")
        
        if new_rows_to_append:
            new_df = pd.DataFrame(new_rows_to_append)
            return new_df
        return pd.DataFrame()
    
    def update_existing_rows(self) -> pd.DataFrame:
        """Update existing rows in MasterDB with changes from NewData"""
        if self.newdata is None or self.masterdb is None:
            raise ValueError("Data not loaded. Call read_data() first.")
        
        updated_master = self.masterdb.copy()
        update_count = 0
        
        for idx, new_row in self.newdata.iterrows():
            matching_row = self.find_matching_rows(new_row, updated_master)
            
            if not matching_row.empty:
                # Found a match, update the row
                match_idx = matching_row.name
                
                # Update all fields from new_row
                for col in new_row.index:
                    if col in updated_master.columns and pd.notna(new_row[col]):
                        old_value = updated_master.at[match_idx, col]
                        new_value = new_row[col]
                        
                        # Only update if value has changed
                        if old_value != new_value:
                            # Handle dtype compatibility
                            try:
                                updated_master.at[match_idx, col] = new_value
                            except (ValueError, TypeError):
                                # Convert to string if dtype mismatch
                                updated_master[col] = updated_master[col].astype(str)
                                updated_master.at[match_idx, col] = str(new_value)
                            update_count += 1
                            print(f"Updated {col} for {new_row.get('Car Name', 'Unknown')}")
        
        print(f"Updated {update_count} fields in existing rows")
        return updated_master
    
    def remove_sold_rows(self) -> pd.DataFrame:
        """Remove rows from MasterDB if Status is Sold in NewData"""
        if self.newdata is None or self.masterdb is None:
            raise ValueError("Data not loaded. Call read_data() first.")
        
        master_copy = self.masterdb.copy()
        removed_count = 0
        
        for idx, new_row in self.newdata.iterrows():
            status = str(new_row.get('Status', '')).strip().upper()
            
            if status == 'SOLD':
                # Find matching row in MasterDB
                matching_row = self.find_matching_rows(new_row, master_copy)
                
                if not matching_row.empty:
                    match_idx = matching_row.name
                    car_name = new_row.get('Car Name', 'Unknown')
                    master_copy = master_copy.drop(match_idx)
                    removed_count += 1
                    print(f"Removed sold car: {car_name}")
        
        print(f"Removed {removed_count} sold rows from MasterDB")
        return master_copy
    
    def process_all(self) -> pd.DataFrame:
        """Execute all data engineering operations"""
        # Read data
        self.read_data()
        
        # Step 1: Remove sold rows first
        print("\n=== Step 1: Removing sold rows ===")
        updated_master = self.remove_sold_rows()
        
        # Step 2: Update existing rows
        print("\n=== Step 2: Updating existing rows ===")
        updated_master = self.update_existing_rows()
        # Update the masterdb reference for next step
        self.masterdb = updated_master
        
        # Step 3: Append new rows
        print("\n=== Step 3: Appending new rows ===")
        new_rows_df = self.process_new_rows()
        
        if not new_rows_df.empty:
            # Ensure column order matches
            if set(new_rows_df.columns) == set(updated_master.columns):
                updated_master = pd.concat([updated_master, new_rows_df], ignore_index=True)
                print(f"Appended {len(new_rows_df)} new rows")
            else:
                print("Warning: Column mismatch between new rows and master DB")
        
        return updated_master
    
    def save_updated_masterdb(self, output_path: str = "output/MasterDB_updated.csv"):
        """Save the updated MasterDB"""
        os.makedirs("output", exist_ok=True)
        updated_master = self.process_all()
        updated_master.to_csv(output_path, index=False)
        print(f"\nUpdated MasterDB saved to {output_path}")
        print(f"Final shape: {updated_master.shape}")
        return updated_master


def main():
    """Main function"""
    engineer = DataEngineer(
        masterdb_path="Question2/MasterDB.csv",
        newdata_path="Question2/NewData.csv"
    )
    
    updated_df = engineer.save_updated_masterdb()
    return updated_df


if __name__ == "__main__":
    main()

