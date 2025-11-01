"""
Question 1: Web Scraping Module
Scrapes car data from HTML files in Question1 folder
"""

import os
import re
import pandas as pd
from bs4 import BeautifulSoup
from typing import List, Dict, Optional


class CarScraper:
    """Scraper for car data from sgCarMart HTML files"""
    
    def __init__(self, base_path: str = "Question1"):
        self.base_path = base_path
        self.data = []
    
    def clean_text(self, text: str) -> str:
        """Clean extracted text"""
        if not text:
            return ""
        return re.sub(r'\s+', ' ', text.strip())
    
    def extract_price(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract price from HTML"""
        try:
            price_elem = soup.find('td', class_='font_red')
            if price_elem:
                price_link = price_elem.find('a')
                if price_link:
                    price_text = price_link.find('strong')
                    if price_text:
                        return self.clean_text(price_text.text)
        except Exception as e:
            print(f"Error extracting price: {e}")
        return None
    
    def extract_value_by_label(self, soup: BeautifulSoup, label: str) -> Optional[str]:
        """Extract value by finding the label in the table"""
        try:
            table = soup.find('table', id='carInfo')
            if not table:
                return None
            
            # Method 1: Look in eachInfo divs (for Mileage, Road Tax, etc.)
            each_infos = table.find_all('div', class_='eachInfo')
            for each_info in each_infos:
                row_title = each_info.find('div', class_='row_title')
                row_info = each_info.find('div', class_='row_info')
                if row_title and row_info:
                    title_text = row_title.get_text()
                    if label.lower() in title_text.lower():
                        info_text = row_info.get_text()
                        # Remove extra text like "as of today" for Dereg Value
                        if 'as of today' in info_text.lower():
                            info_text = info_text.split('as of')[0].strip()
                        # Remove links text for COE, etc.
                        info_text = re.sub(r'\(change\)', '', info_text, flags=re.IGNORECASE).strip()
                        return self.clean_text(info_text)
            
            # Method 2: Look in table rows with strong tags
            rows = table.find_all('tr')
            for row in rows:
                strong_tags = row.find_all('strong')
                for strong in strong_tags:
                    if label.lower() in strong.text.lower():
                        # Find value in the same row
                        # Check if it's in the same cell
                        parent_cell = strong.find_parent('td')
                        if parent_cell:
                            # Look for next sibling td
                            next_td = parent_cell.find_next_sibling('td')
                            if next_td:
                                text = next_td.get_text()
                                if text and label.lower() not in text.lower():
                                    # Clean up text
                                    text = re.sub(r'\(.*?\)', '', text)  # Remove parentheses content
                                    return self.clean_text(text)
                        
                        # Check if value is in same row but different structure
                        all_text = row.get_text()
                        # Extract value after label
                        pattern = rf'{re.escape(label)}[:\s]*([^\n]+)'
                        match = re.search(pattern, all_text, re.IGNORECASE)
                        if match:
                            value = match.group(1).strip()
                            if value and label.lower() not in value.lower():
                                return self.clean_text(value)
        except Exception as e:
            print(f"Error extracting {label}: {e}")
        return None
    
    def extract_car_name(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract car name from title or navigation"""
        try:
            # Try from title
            title = soup.find('title')
            if title:
                title_text = title.text
                # Extract car name from title pattern
                match = re.search(r'Used \d+\s+(.+?)\s+for Sale', title_text)
                if match:
                    return self.clean_text(match.group(1))
            
            # Try from navigation
            nav = soup.find('div', id='text_navigation')
            if nav:
                links = nav.find_all('a')
                if links:
                    last_link = links[-1]
                    return self.clean_text(last_link.text)
        except Exception as e:
            print(f"Error extracting car name: {e}")
        return None
    
    def extract_all_details(self, soup: BeautifulSoup, file_path: str) -> Dict:
        """Extract all car details from HTML"""
        car_data = {
            'file': os.path.basename(file_path),
            'car_name': self.extract_car_name(soup),
            'price': self.extract_price(soup),
        }
        
        # Extract other details
        details_to_extract = [
            'Depreciation', 'Reg Date', 'Mileage', 'Road Tax', 
            'Dereg Value', 'Engine Cap', 'Curb Weight', 'Manufactured',
            'Transmission', 'OMV', 'ARF', 'Power', 'No. of Owners', 'COE'
        ]
        
        for detail in details_to_extract:
            value = self.extract_value_by_label(soup, detail)
            car_data[detail.lower().replace(' ', '_')] = value
        
        # Also try to extract from the detailed info section
        try:
            info_section = soup.find('div', class_='box')
            if info_section:
                # Look for specific patterns
                all_text = info_section.get_text()
                
                # Extract mileage pattern
                mileage_match = re.search(r'(\d{1,3}(?:,\d{3})*\s*(?:km|KM))', all_text)
                if mileage_match and not car_data.get('mileage'):
                    car_data['mileage'] = mileage_match.group(1)
                
                # Extract engine capacity
                engine_match = re.search(r'(\d{1,4}(?:,\d{3})*\s*(?:cc|CC))', all_text)
                if engine_match and not car_data.get('engine_cap'):
                    car_data['engine_cap'] = engine_match.group(1)
        except Exception as e:
            print(f"Error in detailed extraction: {e}")
        
        return car_data
    
    def scrape_file(self, file_path: str) -> Dict:
        """Scrape a single HTML file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            soup = BeautifulSoup(content, 'lxml')
            car_data = self.extract_all_details(soup, file_path)
            return car_data
        except Exception as e:
            print(f"Error scraping {file_path}: {e}")
            return {'file': os.path.basename(file_path), 'error': str(e)}
    
    def scrape_all(self) -> pd.DataFrame:
        """Scrape all HTML files in the base path"""
        html_files = []
        
        # Find all HTML files
        for root, dirs, files in os.walk(self.base_path):
            for file in files:
                if file.endswith('.html'):
                    html_files.append(os.path.join(root, file))
        
        print(f"Found {len(html_files)} HTML files to scrape")
        
        # Scrape each file
        for file_path in html_files:
            print(f"Scraping {file_path}...")
            car_data = self.scrape_file(file_path)
            self.data.append(car_data)
        
        # Convert to DataFrame
        df = pd.DataFrame(self.data)
        return df


def main():
    """Main function to run the scraper"""
    scraper = CarScraper(base_path="Question1")
    df = scraper.scrape_all()
    
    # Save to CSV
    output_path = "output/question1_scraped_data.csv"
    os.makedirs("output", exist_ok=True)
    df.to_csv(output_path, index=False)
    
    print(f"\nScraping complete! Found {len(df)} records")
    print(f"Data saved to {output_path}")
    print("\nFirst few rows:")
    print(df.head())
    
    return df


if __name__ == "__main__":
    main()

