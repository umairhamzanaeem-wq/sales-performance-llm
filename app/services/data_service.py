import pandas as pd
import json
import os
from typing import Dict, Any, List
from datetime import datetime, timedelta
import numpy as np

class DataService:
    def __init__(self):
        """Initialize data service"""
        self.data_file = "data/sales_data.csv"
        self.ensure_data_directory()
        self.load_or_create_sample_data()
    
    def ensure_data_directory(self):
        """Ensure data directory exists"""
        os.makedirs("data", exist_ok=True)
    
    def load_or_create_sample_data(self):
        """Load existing data or create sample data if none exists"""
        if not os.path.exists(self.data_file):
            self.create_sample_data()
    
    def create_sample_data(self):
        """Create sample sales data for testing"""
        # Check if we have the real sales performance data
        real_data_file = "sales_performance_data.csv"
        if os.path.exists(real_data_file):
            print("Found real sales performance data. Loading it instead of creating sample data...")
            self.load_real_sales_data(real_data_file)
            return
        
        # Generate sample data if no real data found
        np.random.seed(42)
        
        # Sample representatives
        reps = [f"REP_{i:03d}" for i in range(1, 11)]
        
        # Sample products
        products = ["Laptop", "Smartphone", "Tablet", "Monitor", "Keyboard", "Mouse", "Headphones", "Speaker"]
        
        # Sample regions
        regions = ["North", "South", "East", "West", "Central"]
        
        # Sample customer types
        customer_types = ["Enterprise", "SMB", "Individual", "Government"]
        
        # Generate 100 sample records
        data = []
        start_date = datetime(2024, 1, 1)
        
        for i in range(100):
            rep_id = np.random.choice(reps)
            date = start_date + timedelta(days=np.random.randint(0, 300))
            amount = np.random.uniform(100, 5000)
            product = np.random.choice(products)
            region = np.random.choice(regions)
            customer_type = np.random.choice(customer_types)
            
            data.append({
                'rep_id': rep_id,
                'date': date,
                'amount': round(amount, 2),
                'product': product,
                'region': region,
                'customer_type': customer_type
            })
        
        # Create DataFrame and save
        df = pd.DataFrame(data)
        df.to_csv(self.data_file, index=False)
        print(f"Sample data created with {len(data)} records")
    
    def load_real_sales_data(self, csv_file: str):
        """Load real sales performance data from CSV"""
        try:
            print(f"Loading real sales data from {csv_file}...")
            
            # Read the CSV file
            df = pd.read_csv(csv_file)
            
            # Convert to our format
            converted_data = []
            
            for _, row in df.iterrows():
                # Create a sales record in the expected format
                # Handle NaN values in revenue fields
                revenue_confirmed = float(row['revenue_confirmed']) if pd.notna(row['revenue_confirmed']) else 0.0
                revenue_pending = float(row['revenue_pending']) if pd.notna(row['revenue_pending']) else 0.0
                total_amount = revenue_confirmed + revenue_pending
                
                sales_record = {
                    'rep_id': str(row['employee_id']),  # Ensure it's a string
                    'employee_name': str(row['employee_name']) if pd.notna(row['employee_name']) else 'Unknown',  # Include employee name
                    'date': row['dated'],  # Keep as string to avoid datetime parsing issues
                    'amount': total_amount,
                    'product': 'Sales Service',
                    'region': 'General',
                    'customer_type': 'Mixed',
                    # Additional performance metrics
                    'lead_taken': int(row['lead_taken']) if pd.notna(row['lead_taken']) else 0,
                    'tours_booked': int(row['tours_booked']) if pd.notna(row['tours_booked']) else 0,
                    'applications': int(row['applications']) if pd.notna(row['applications']) else 0,
                    'revenue_confirmed': revenue_confirmed,
                    'revenue_pending': revenue_pending,
                    'tours_per_lead': float(row['tours_per_lead']) if pd.notna(row['tours_per_lead']) else 0.0,
                    'apps_per_tour': float(row['apps_per_tour']) if pd.notna(row['apps_per_tour']) else 0.0,
                    'avg_deal_value_30_days': float(row['avg_deal_value_30_days']) if pd.notna(row['avg_deal_value_30_days']) else 0.0,
                    'avg_close_rate_30_days': float(row['avg_close_rate_30_days']) if pd.notna(row['avg_close_rate_30_days']) else 0.0
                }
                
                converted_data.append(sales_record)
            
            # Create DataFrame and save
            df_converted = pd.DataFrame(converted_data)
            # Ensure rep_id is stored as string
            df_converted['rep_id'] = df_converted['rep_id'].astype(str)
            df_converted.to_csv(self.data_file, index=False)
            print(f"Real sales data loaded with {len(converted_data)} records")
            
        except Exception as e:
            print(f"Error loading real sales data: {e}")
            # Fall back to sample data
            self.create_sample_data()
    
    def get_all_data(self) -> pd.DataFrame:
        """Get all sales data"""
        try:
            df = pd.read_csv(self.data_file)
            # Convert date column to datetime safely
            try:
                df['date'] = pd.to_datetime(df['date'])
            except:
                # If conversion fails, keep as string
                pass
            return df
        except Exception as e:
            print(f"Error loading data: {e}")
            return pd.DataFrame()
    
    def get_rep_data(self, rep_id: str) -> pd.DataFrame:
        """Get data for a specific representative"""
        df = self.get_all_data()
        if not df.empty:
            # Convert rep_id to string for comparison
            df['rep_id'] = df['rep_id'].astype(str)
            return df[df['rep_id'] == str(rep_id)]
        return pd.DataFrame()
    
    def save_data(self, df: pd.DataFrame):
        """Save new data to the system"""
        try:
            # Load existing data
            existing_df = self.get_all_data()
            
            if existing_df.empty:
                # If no existing data, save the new data directly
                df.to_csv(self.data_file, index=False)
            else:
                # Append new data to existing data
                combined_df = pd.concat([existing_df, df], ignore_index=True)
                combined_df.to_csv(self.data_file, index=False)
            
            print(f"Data saved successfully. Total records: {len(self.get_all_data())}")
        except Exception as e:
            print(f"Error saving data: {e}")
            raise
    
    def calculate_trend_metrics(self, data: pd.DataFrame, time_period: str) -> Dict[str, Any]:
        """Calculate trend metrics for the specified time period"""
        try:
            # Ensure date column is datetime
            data['date'] = pd.to_datetime(data['date'])
            
            # Group by time period
            if time_period == 'daily':
                grouped = data.groupby(data['date'].dt.date)['amount'].sum()
            elif time_period == 'weekly':
                grouped = data.groupby(data['date'].dt.isocalendar().week)['amount'].sum()
            elif time_period == 'monthly':
                grouped = data.groupby(data['date'].dt.to_period('M'))['amount'].sum()
            elif time_period == 'quarterly':
                grouped = data.groupby(data['date'].dt.to_period('Q'))['amount'].sum()
            else:
                grouped = data.groupby(data['date'].dt.to_period('M'))['amount'].sum()
            
            # Calculate metrics
            values = list(grouped.values)
            periods = list(grouped.keys())
            
            if len(values) < 2:
                return {
                    "error": "Insufficient data for trend analysis",
                    "periods": len(periods),
                    "total_sales": sum(values) if values else 0
                }
            
            # Calculate trend metrics
            growth_rate = ((values[-1] - values[0]) / values[0]) * 100 if values[0] != 0 else 0
            
            # Calculate moving average (if enough data)
            moving_avg = []
            if len(values) >= 3:
                for i in range(2, len(values)):
                    moving_avg.append(sum(values[i-2:i+1]) / 3)
            
            # Calculate volatility (standard deviation)
            volatility = np.std(values) if len(values) > 1 else 0
            
            # Simple forecast (linear trend)
            if len(values) >= 2:
                slope = (values[-1] - values[0]) / (len(values) - 1)
                forecast_next = values[-1] + slope
                forecast_next_2 = forecast_next + slope
                forecast_next_3 = forecast_next_2 + slope
            else:
                forecast_next = values[-1] if values else 0
                forecast_next_2 = forecast_next
                forecast_next_3 = forecast_next
            
            return {
                "total_periods": len(periods),
                "total_sales": sum(values),
                "average_per_period": sum(values) / len(values),
                "growth_rate_percent": round(growth_rate, 2),
                "highest_period": max(values),
                "lowest_period": min(values),
                "volatility": round(volatility, 2),
                "moving_average": moving_avg[-3:] if moving_avg else [],
                "forecast": {
                    "next_period": round(forecast_next, 2),
                    "next_2_periods": round(forecast_next_2, 2),
                    "next_3_periods": round(forecast_next_3, 2)
                },
                "trend_direction": "increasing" if growth_rate > 0 else "decreasing" if growth_rate < 0 else "stable"
            }
            
        except Exception as e:
            return {
                "error": f"Error calculating trend metrics: {str(e)}",
                "periods": 0,
                "total_sales": 0
            }
    
    def get_top_performers(self, limit: int = 5) -> List[Dict[str, Any]]:
        """Get top performing representatives"""
        df = self.get_all_data()
        if df.empty:
            return []
        
        top_performers = df.groupby('rep_id')['amount'].sum().nlargest(limit)
        
        return [
            {
                "rep_id": rep_id,
                "total_sales": float(total_sales),
                "rank": i + 1
            }
            for i, (rep_id, total_sales) in enumerate(top_performers.items())
        ]
    
    def get_product_performance(self) -> Dict[str, float]:
        """Get product performance summary"""
        df = self.get_all_data()
        if df.empty:
            return {}
        
        return df.groupby('product')['amount'].sum().to_dict()
    
    def get_regional_performance(self) -> Dict[str, float]:
        """Get regional performance summary"""
        df = self.get_all_data()
        if df.empty:
            return {}
        
        return df.groupby('region')['amount'].sum().to_dict()
