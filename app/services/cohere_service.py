import cohere
import pandas as pd
import json
from typing import Dict, Any, List
import os
from datetime import datetime

class CohereService:
    def __init__(self):
        """Initialize Cohere service with free tier"""
        # You can get a free API key from https://cohere.ai/
        # Free tier includes: 5 requests/minute, 100 requests/day
        self.api_key = os.getenv("COHERE_API_KEY", "your-cohere-api-key-here")
        
        try:
            self.co = cohere.Client(self.api_key)
            self.api_available = True
            print("✅ Cohere API configured successfully")
            print("🆓 Using Cohere Free Tier (5 req/min, 100 req/day)")
        except Exception as e:
            print(f"❌ Error configuring Cohere API: {e}")
            self.api_available = False
            print("🔄 Falling back to local analysis")

    def _generate_cohere_analysis(self, prompt: str) -> str:
        """Generate analysis using Cohere API"""
        try:
            response = self.co.chat(
                model='command-r-plus',
                message=prompt,
                temperature=0.7
            )
            return response.text.strip()
        except Exception as e:
            print(f"Cohere API error: {e}")
            return f"Analysis could not be generated due to: {str(e)}"

    def analyze_individual_performance(self, data: pd.DataFrame, rep_id: str) -> Dict[str, Any]:
        """Analyze individual sales representative performance using Cohere"""
        try:
            # Check if we have data for this rep
            data['rep_id'] = data['rep_id'].astype(str)
            rep_data = data[data['rep_id'] == str(rep_id)]
            if rep_data.empty:
                return {"error": f"No data found for representative {rep_id}"}

            # Get representative name
            rep_name = "Unknown"
            if 'employee_name' in rep_data.columns:
                rep_name = rep_data['employee_name'].iloc[0] if not rep_data['employee_name'].empty else "Unknown"

            # Calculate metrics
            total_sales = rep_data['amount'].sum()
            total_transactions = len(rep_data)
            avg_sale = total_sales / total_transactions if total_transactions > 0 else 0
            
            total_leads = rep_data['lead_taken'].sum() if 'lead_taken' in rep_data.columns else 0
            total_tours = rep_data['tours_booked'].sum() if 'tours_booked' in rep_data.columns else 0
            total_applications = rep_data['applications'].sum() if 'applications' in rep_data.columns else 0
            
            lead_to_tour_rate = (total_tours / total_leads * 100) if total_leads > 0 else 0
            tour_to_app_rate = (total_applications / total_tours * 100) if total_tours > 0 else 0
            lead_to_app_rate = (total_applications / total_leads * 100) if total_leads > 0 else 0

            # Try Cohere API first
            if self.api_available:
                try:
                    prompt = f"""
                    Analyze the sales performance of {rep_name} (Representative ID: {rep_id}) based on the following data:

                    Representative Information:
                    - Name: {rep_name}
                    - ID: {rep_id}

                    Performance Metrics:
                    - Total Sales: ${total_sales:,.2f}
                    - Total Transactions: {total_transactions}
                    - Average Sale Value: ${avg_sale:,.2f}
                    - Total Leads Generated: {total_leads}
                    - Total Tours Booked: {total_tours}
                    - Total Applications: {total_applications}
                    - Lead to Tour Rate: {lead_to_tour_rate:.1f}%
                    - Tour to Application Rate: {tour_to_app_rate:.1f}%
                    - Lead to Application Rate: {lead_to_app_rate:.1f}%

                    Please provide a comprehensive analysis including:
                    1. Overall performance assessment (1-10 scale)
                    2. Key strengths and areas for improvement
                    3. Specific actionable recommendations
                    4. Performance insights and trends
                    5. Strategic advice for growth

                    Format your response as a professional sales performance analysis report for {rep_name}.
                    """

                    analysis = self._generate_cohere_analysis(prompt)

                    return {
                        "rep_id": rep_id,
                        "rep_name": rep_name,
                        "analysis": analysis,
                        "metrics": {
                            "total_sales": total_sales,
                            "total_transactions": total_transactions,
                            "average_sale": avg_sale,
                            "lead_to_tour_rate": round(lead_to_tour_rate, 1),
                            "tour_to_app_rate": round(tour_to_app_rate, 1),
                            "lead_to_app_rate": round(lead_to_app_rate, 1)
                        }
                    }
                except Exception as e:
                    print(f"Cohere API error: {e}")
                    self.api_available = False
                    # Fall back to local analysis
                    return self._generate_local_analysis(data, rep_id, "individual")
            else:
                # Use local analysis
                return self._generate_local_analysis(data, rep_id, "individual")

        except Exception as e:
            return {"error": f"Error analyzing individual performance: {str(e)}"}

    def analyze_team_performance(self, data: pd.DataFrame) -> Dict[str, Any]:
        """Analyze overall team performance using Cohere"""
        try:
            # Calculate team metrics
            total_sales = data['amount'].sum()
            total_transactions = len(data)
            unique_reps = data['rep_id'].nunique()
            avg_sale = total_sales / total_transactions if total_transactions > 0 else 0

            total_leads = data['lead_taken'].sum() if 'lead_taken' in data.columns else 0
            total_tours = data['tours_booked'].sum() if 'tours_booked' in data.columns else 0
            total_applications = data['applications'].sum() if 'applications' in data.columns else 0

            lead_to_tour_rate = (total_tours / total_leads * 100) if total_leads > 0 else 0
            tour_to_app_rate = (total_applications / total_tours * 100) if total_tours > 0 else 0
            lead_to_app_rate = (total_applications / total_leads * 100) if total_leads > 0 else 0

            # Get date range
            if 'date' in data.columns:
                try:
                    data['date'] = pd.to_datetime(data['date'])
                    date_range = f"{data['date'].min()} to {data['date'].max()}"
                except:
                    date_range = "Available period"
            else:
                date_range = "Available period"

            # Try Cohere API first
            if self.api_available:
                try:
                    prompt = f"""
                    Analyze the overall sales team performance based on the following data:

                    Team Overview:
                    - Total Team Sales: ${total_sales:,.2f}
                    - Total Transactions: {total_transactions:,}
                    - Active Representatives: {unique_reps}
                    - Average Sale Value: ${avg_sale:,.2f}
                    - Period: {date_range}

                    Lead Generation & Conversion:
                    - Total Leads Generated: {total_leads:,}
                    - Total Tours Booked: {total_tours:,}
                    - Total Applications: {total_applications:,}
                    - Team Lead to Tour Rate: {lead_to_tour_rate:.1f}%
                    - Team Tour to Application Rate: {tour_to_app_rate:.1f}%
                    - Team Lead to Application Rate: {lead_to_app_rate:.1f}%

                    Please provide a comprehensive team analysis including:
                    1. Overall team performance assessment
                    2. Key strengths and competitive advantages
                    3. Areas for improvement and development opportunities
                    4. Specific actionable recommendations for team growth
                    5. Team performance rating and strategic insights

                    Format your response as a detailed team performance analysis report.
                    """

                    analysis = self._generate_cohere_analysis(prompt)

                    return {
                        "analysis": analysis,
                        "team_metrics": {
                            "total_sales": total_sales,
                            "total_transactions": total_transactions,
                            "unique_representatives": unique_reps,
                            "average_sale": avg_sale,
                            "period": date_range,
                            "lead_to_tour_rate": round(lead_to_tour_rate, 1),
                            "tour_to_app_rate": round(tour_to_app_rate, 1),
                            "lead_to_app_rate": round(lead_to_app_rate, 1)
                        }
                    }
                except Exception as e:
                    print(f"Cohere API error: {e}")
                    self.api_available = False
                    # Fall back to local analysis
                    return self._generate_local_analysis(data, None, "team")
            else:
                # Use local analysis
                return self._generate_local_analysis(data, None, "team")

        except Exception as e:
            return {"error": f"Error analyzing team performance: {str(e)}"}

    def analyze_performance_trends(self, data: pd.DataFrame, time_period: str = "monthly") -> Dict[str, Any]:
        """Analyze sales performance trends using Cohere"""
        try:
            # Ensure date column exists and is datetime
            if 'date' not in data.columns:
                return {"error": "Date column not available for trend analysis"}

            try:
                data['date'] = pd.to_datetime(data['date'])
            except:
                return {"error": "Unable to parse date column for trend analysis"}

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

            if len(grouped) < 2:
                return {"error": "Insufficient data for trend analysis"}

            # Calculate trend metrics
            values = list(grouped.values)
            periods = list(grouped.keys())
            growth_rate = ((values[-1] - values[0]) / values[0]) * 100 if values[0] != 0 else 0

            # Try Cohere API first
            if self.api_available:
                try:
                    prompt = f"""
                    Analyze the sales performance trends based on the following data:

                    Trend Analysis:
                    - Time Period: {time_period}
                    - Total Periods: {len(periods)}
                    - Total Sales: ${sum(values):,.2f}
                    - Growth Rate: {growth_rate:.1f}%
                    - Trend Direction: {"increasing" if growth_rate > 0 else "decreasing" if growth_rate < 0 else "stable"}

                    Period Breakdown:
                    {chr(10).join([f"- {period}: ${value:,.2f}" for period, value in zip(periods, values)])}

                    Please provide a comprehensive trend analysis including:
                    1. Overall trend assessment and direction
                    2. Key factors influencing the trend
                    3. Seasonal patterns or anomalies
                    4. Forecast and predictions
                    5. Strategic recommendations for future planning

                    Format your response as a detailed trend analysis report.
                    """

                    analysis = self._generate_cohere_analysis(prompt)

                    return {
                        "analysis": analysis,
                        "trend_metrics": {
                            "time_period": time_period,
                            "total_periods": len(periods),
                            "total_sales": sum(values),
                            "growth_rate": round(growth_rate, 1),
                            "trend_direction": "increasing" if growth_rate > 0 else "decreasing" if growth_rate < 0 else "stable",
                            "period_breakdown": [{"period": str(period), "sales": value} for period, value in zip(periods, values)]
                        }
                    }
                except Exception as e:
                    print(f"Cohere API error: {e}")
                    self.api_available = False
                    # Fall back to local analysis
                    return self._generate_local_analysis(data, None, "trends")
            else:
                # Use local analysis
                return self._generate_local_analysis(data, None, "trends")

        except Exception as e:
            return {"error": f"Error analyzing performance trends: {str(e)}"}

    def _generate_local_analysis(self, data: pd.DataFrame, rep_id: str = None, analysis_type: str = "individual") -> Dict[str, Any]:
        """Fallback local analysis when Cohere API is not available"""
        try:
            if analysis_type == "individual" and rep_id:
                # Individual performance analysis
                data['rep_id'] = data['rep_id'].astype(str)
                rep_data = data[data['rep_id'] == str(rep_id)]
                if rep_data.empty:
                    return {"error": f"No data found for representative {rep_id}"}
                
                # Get representative name
                rep_name = "Unknown"
                if 'employee_name' in rep_data.columns:
                    rep_name = rep_data['employee_name'].iloc[0] if not rep_data['employee_name'].empty else "Unknown"
                
                total_sales = rep_data['amount'].sum()
                total_transactions = len(rep_data)
                avg_sale = total_sales / total_transactions if total_transactions > 0 else 0
                
                total_leads = rep_data['lead_taken'].sum() if 'lead_taken' in rep_data.columns else 0
                total_tours = rep_data['tours_booked'].sum() if 'tours_booked' in rep_data.columns else 0
                total_applications = rep_data['applications'].sum() if 'applications' in rep_data.columns else 0
                
                lead_to_tour_rate = (total_tours / total_leads * 100) if total_leads > 0 else 0
                tour_to_app_rate = (total_applications / total_tours * 100) if total_tours > 0 else 0
                lead_to_app_rate = (total_applications / total_leads * 100) if total_leads > 0 else 0
                
                analysis = f"""
                📊 LOCAL PERFORMANCE ANALYSIS FOR {rep_name} (ID: {rep_id})
                
                Performance Summary:
                • Total Sales: ${total_sales:,.2f}
                • Total Transactions: {total_transactions}
                • Average Sale: ${avg_sale:,.2f}
                • Lead to Tour Rate: {lead_to_tour_rate:.1f}%
                • Tour to Application Rate: {tour_to_app_rate:.1f}%
                • Lead to Application Rate: {lead_to_app_rate:.1f}%
                
                This is a local analysis generated when Cohere AI is unavailable.
                For more detailed insights, please ensure Cohere API is accessible.
                """
                
                return {
                    "rep_id": rep_id,
                    "rep_name": rep_name,
                    "analysis": analysis,
                    "metrics": {
                        "total_sales": total_sales,
                        "total_transactions": total_transactions,
                        "average_sale": avg_sale,
                        "lead_to_tour_rate": round(lead_to_tour_rate, 1),
                        "tour_to_app_rate": round(tour_to_app_rate, 1),
                        "lead_to_app_rate": round(lead_to_app_rate, 1)
                    }
                }
            
            elif analysis_type == "team":
                # Team performance analysis
                total_sales = data['amount'].sum()
                total_transactions = len(data)
                unique_reps = data['rep_id'].nunique()
                avg_sale = total_sales / total_transactions if total_transactions > 0 else 0
                
                total_leads = data['lead_taken'].sum() if 'lead_taken' in data.columns else 0
                total_tours = data['tours_booked'].sum() if 'tours_booked' in data.columns else 0
                total_applications = data['applications'].sum() if 'applications' in data.columns else 0
                
                lead_to_tour_rate = (total_tours / total_leads * 100) if total_leads > 0 else 0
                tour_to_app_rate = (total_applications / total_tours * 100) if total_tours > 0 else 0
                lead_to_app_rate = (total_applications / total_leads * 100) if total_leads > 0 else 0
                
                analysis = f"""
                📊 LOCAL TEAM PERFORMANCE ANALYSIS
                
                Team Overview:
                • Total Sales: ${total_sales:,.2f}
                • Total Transactions: {total_transactions:,}
                • Active Representatives: {unique_reps}
                • Average Sale: ${avg_sale:,.2f}
                • Lead to Tour Rate: {lead_to_tour_rate:.1f}%
                • Tour to Application Rate: {tour_to_app_rate:.1f}%
                • Lead to Application Rate: {lead_to_app_rate:.1f}%
                
                This is a local analysis generated when Cohere AI is unavailable.
                For more detailed insights, please ensure Cohere API is accessible.
                """
                
                return {
                    "analysis": analysis,
                    "team_metrics": {
                        "total_sales": total_sales,
                        "total_transactions": total_transactions,
                        "unique_representatives": unique_reps,
                        "average_sale": avg_sale,
                        "lead_to_tour_rate": round(lead_to_tour_rate, 1),
                        "tour_to_app_rate": round(tour_to_app_rate, 1),
                        "lead_to_app_rate": round(lead_to_app_rate, 1)
                    }
                }
            
            elif analysis_type == "trends":
                # Trend analysis
                if 'date' not in data.columns:
                    return {"error": "Date column not available for trend analysis"}
                
                try:
                    data['date'] = pd.to_datetime(data['date'])
                    grouped = data.groupby(data['date'].dt.to_period('M'))['amount'].sum()
                    
                    if len(grouped) < 2:
                        return {"error": "Insufficient data for trend analysis"}
                    
                    values = list(grouped.values)
                    periods = list(grouped.keys())
                    growth_rate = ((values[-1] - values[0]) / values[0]) * 100 if values[0] != 0 else 0
                    
                    analysis = f"""
                    📊 LOCAL TREND ANALYSIS
                    
                    Trend Summary:
                    • Time Period: Monthly
                    • Total Periods: {len(periods)}
                    • Total Sales: ${sum(values):,.2f}
                    • Growth Rate: {growth_rate:.1f}%
                    • Trend Direction: {"increasing" if growth_rate > 0 else "decreasing" if growth_rate < 0 else "stable"}
                    
                    This is a local analysis generated when Cohere AI is unavailable.
                    For more detailed insights, please ensure Cohere API is accessible.
                    """
                    
                    return {
                        "analysis": analysis,
                        "trend_metrics": {
                            "time_period": "monthly",
                            "total_periods": len(periods),
                            "total_sales": sum(values),
                            "growth_rate": round(growth_rate, 1),
                            "trend_direction": "increasing" if growth_rate > 0 else "decreasing" if growth_rate < 0 else "stable",
                            "period_breakdown": [{"period": str(period), "sales": value} for period, value in zip(periods, values)]
                        }
                    }
                except:
                    return {"error": "Unable to parse date column for trend analysis"}
            
            return {"error": "Invalid analysis type"}
            
        except Exception as e:
            return {"error": f"Error in local analysis: {str(e)}"}
