import google.generativeai as genai
import pandas as pd
import json
from typing import Dict, Any, List
import os
from datetime import datetime

class LLMService:
    def __init__(self):
        """Initialize LLM service with Google Gemini API"""
        # Configure Gemini API
        genai.configure(api_key="AIzaSyCKfvu7R9uLgMaI4LIHxGNZYcovYq5XB90")
        
        # Initialize the model
        try:
            # List available models to find the correct one
            models = genai.list_models()
            print(f"Available models: {[model.name for model in models]}")
            
            # Try different model names
            model_names = ['gemini-1.5-pro', 'gemini-pro', 'gemini-1.0-pro']
            self.model = None
            
            for model_name in model_names:
                try:
                    self.model = genai.GenerativeModel(model_name)
                    print(f"✅ Using model: {model_name}")
                    break
                except:
                    continue
            
            if self.model:
                self.api_available = True
                print("✅ Gemini API configured successfully")
            else:
                self.api_available = False
                print("❌ No compatible Gemini model found")
        except Exception as e:
            print(f"❌ Error configuring Gemini API: {e}")
            self.api_available = False
        
        # Always use local analysis for now to avoid quota issues
        self.api_available = False
        print("🔄 Using local analysis to avoid API quota limits")

    def _generate_local_analysis(self, data: pd.DataFrame, rep_id: str = None, analysis_type: str = "individual") -> Dict[str, Any]:
        """Generate local analysis when Gemini API is not available"""
        try:
            if analysis_type == "individual" and rep_id:
                # Individual performance analysis
                # Ensure rep_id is string for comparison
                data['rep_id'] = data['rep_id'].astype(str)
                rep_data = data[data['rep_id'] == str(rep_id)]
                if rep_data.empty:
                    return {"error": f"No data found for representative {rep_id}"}
                
                total_sales = rep_data['amount'].sum()
                total_transactions = len(rep_data)
                avg_sale = total_sales / total_transactions if total_transactions > 0 else 0
                
                # Calculate performance metrics
                total_leads = rep_data['lead_taken'].sum() if 'lead_taken' in rep_data.columns else 0
                total_tours = rep_data['tours_booked'].sum() if 'tours_booked' in rep_data.columns else 0
                total_applications = rep_data['applications'].sum() if 'applications' in rep_data.columns else 0
                
                lead_to_tour_rate = (total_tours / total_leads * 100) if total_leads > 0 else 0
                tour_to_app_rate = (total_applications / total_tours * 100) if total_tours > 0 else 0
                
                # Performance rating based on metrics
                performance_score = min(10, max(1, (total_sales / 50000) * 5 + (lead_to_tour_rate / 10) + (tour_to_app_rate / 10)))
                
                # Calculate additional metrics
                avg_tours_per_lead = rep_data['tours_per_lead'].mean() if 'tours_per_lead' in rep_data.columns else 0
                avg_apps_per_tour = rep_data['apps_per_tour'].mean() if 'apps_per_tour' in rep_data.columns else 0
                avg_deal_value = rep_data['avg_deal_value_30_days'].mean() if 'avg_deal_value_30_days' in rep_data.columns else 0
                avg_close_rate = rep_data['avg_close_rate_30_days'].mean() if 'avg_close_rate_30_days' in rep_data.columns else 0
                
                # Performance assessment
                if performance_score >= 8:
                    performance_level = "EXCELLENT"
                    performance_color = "🟢"
                elif performance_score >= 6:
                    performance_level = "GOOD"
                    performance_color = "🟡"
                elif performance_score >= 4:
                    performance_level = "AVERAGE"
                    performance_color = "🟠"
                else:
                    performance_level = "NEEDS IMPROVEMENT"
                    performance_color = "🔴"
                
                analysis = f"""
                {performance_color} PERFORMANCE ANALYSIS FOR REPRESENTATIVE {rep_id}
                {'='*60}
                
                📊 PERFORMANCE SUMMARY:
                • Performance Level: {performance_level} ({performance_score:.1f}/10)
                • Total Sales: ${total_sales:,.2f}
                • Total Transactions: {total_transactions:,}
                • Average Sale Value: ${avg_sale:,.2f}
                
                📈 KEY PERFORMANCE METRICS:
                • Leads Generated: {total_leads:,}
                • Tours Booked: {total_tours:,}
                • Applications: {total_applications:,}
                • Lead to Tour Rate: {lead_to_tour_rate:.1f}%
                • Tour to Application Rate: {tour_to_app_rate:.1f}%
                • Average Tours per Lead: {avg_tours_per_lead:.2f}
                • Average Applications per Tour: {avg_apps_per_tour:.2f}
                • Average Deal Value (30 days): ${avg_deal_value:,.2f}
                • Average Close Rate (30 days): {avg_close_rate:.1f}%
                
                🎯 PERFORMANCE INSIGHTS:
                {self._generate_performance_insights(performance_score, lead_to_tour_rate, tour_to_app_rate, avg_sale)}
                
                💡 STRATEGIC RECOMMENDATIONS:
                {self._generate_recommendations(performance_score, lead_to_tour_rate, tour_to_app_rate, avg_sale)}
                
                📅 NEXT STEPS:
                • Schedule weekly performance review meetings
                • Implement suggested improvement strategies
                • Track progress on key metrics monthly
                • Consider additional training if needed
                """
                
                return {
                    "rep_id": rep_id,
                    "analysis": analysis,
                    "metrics": {
                        "total_sales": total_sales,
                        "total_transactions": total_transactions,
                        "average_sale": avg_sale,
                        "performance_score": round(performance_score, 1),
                        "lead_to_tour_rate": round(lead_to_tour_rate, 1),
                        "tour_to_app_rate": round(tour_to_app_rate, 1)
                    }
                }
            
            elif analysis_type == "team":
                # Team performance analysis
                total_sales = data['amount'].sum()
                total_transactions = len(data)
                unique_reps = data['rep_id'].nunique()
                avg_sale = total_sales / total_transactions if total_transactions > 0 else 0
                
                # Top performers
                top_performers = data.groupby('rep_id')['amount'].sum().nlargest(3)
                
                # Performance metrics
                total_leads = data['lead_taken'].sum() if 'lead_taken' in data.columns else 0
                total_tours = data['tours_booked'].sum() if 'tours_booked' in data.columns else 0
                total_applications = data['applications'].sum() if 'applications' in data.columns else 0
                
                lead_to_tour_rate = (total_tours / total_leads * 100) if total_leads > 0 else 0
                tour_to_app_rate = (total_applications / total_tours * 100) if total_tours > 0 else 0
                
                analysis = f"""
                TEAM PERFORMANCE ANALYSIS
                
                OVERALL SUMMARY:
                - Total Team Sales: ${total_sales:,.2f}
                - Total Transactions: {total_transactions:,}
                - Active Representatives: {unique_reps}
                - Average Sale Value: ${avg_sale:,.2f}
                
                PERFORMANCE METRICS:
                - Total Leads Generated: {total_leads:,}
                - Total Tours Booked: {total_tours:,}
                - Total Applications: {total_applications:,}
                - Team Lead to Tour Rate: {lead_to_tour_rate:.1f}%
                - Team Tour to Application Rate: {tour_to_app_rate:.1f}%
                
                TOP PERFORMERS:
                {chr(10).join([f"- Representative {rep_id}: ${amount:,.2f}" for rep_id, amount in top_performers.items()])}
                
                TEAM RECOMMENDATIONS:
                - Implement lead scoring to improve tour booking efficiency
                - Standardize tour presentation process across team
                - Provide regular training on objection handling
                - Establish weekly performance review meetings
                - Consider incentive programs for top performers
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
                        "top_performers": [{"rep_id": rep_id, "total_sales": amount} for rep_id, amount in top_performers.items()]
                    }
                }
            
            elif analysis_type == "trends":
                # Trend analysis
                if 'date' in data.columns:
                    data['date'] = pd.to_datetime(data['date'])
                    data = data.sort_values('date')
                    
                    # Monthly trends
                    monthly_sales = data.groupby(data['date'].dt.to_period('M'))['amount'].sum()
                    
                    if len(monthly_sales) >= 2:
                        growth_rate = ((monthly_sales.iloc[-1] - monthly_sales.iloc[0]) / monthly_sales.iloc[0]) * 100
                        trend_direction = "increasing" if growth_rate > 0 else "decreasing" if growth_rate < 0 else "stable"
                    else:
                        growth_rate = 0
                        trend_direction = "stable"
                    
                    analysis = f"""
                    SALES TREND ANALYSIS
                    
                    TREND SUMMARY:
                    - Total Sales Period: ${data['amount'].sum():,.2f}
                    - Number of Months: {len(monthly_sales)}
                    - Growth Rate: {growth_rate:.1f}%
                    - Trend Direction: {trend_direction}
                    
                    MONTHLY BREAKDOWN:
                    {chr(10).join([f"- {period}: ${amount:,.2f}" for period, amount in monthly_sales.items()])}
                    
                    FORECAST INSIGHTS:
                    - Based on current trend, expect {trend_direction} performance
                    - Focus on maintaining momentum if positive trend
                    - Address performance issues if negative trend
                    - Consider seasonal factors in planning
                    """
                    
                    return {
                        "analysis": analysis,
                        "trend_metrics": {
                            "total_sales": data['amount'].sum(),
                            "growth_rate": round(growth_rate, 1),
                            "trend_direction": trend_direction,
                            "monthly_breakdown": [{"period": str(period), "sales": amount} for period, amount in monthly_sales.items()]
                        }
                    }
                else:
                    return {"error": "Date column not available for trend analysis"}
            
        except Exception as e:
            return {"error": f"Error generating local analysis: {str(e)}"}

    def _generate_performance_insights(self, performance_score: float, lead_to_tour_rate: float, tour_to_app_rate: float, avg_sale: float) -> str:
        """Generate performance insights based on metrics"""
        insights = []
        
        if performance_score >= 8:
            insights.append("• Outstanding performance across all key metrics")
            insights.append("• Strong conversion rates indicate excellent sales skills")
            insights.append("• High average sale value shows premium positioning")
        elif performance_score >= 6:
            insights.append("• Solid performance with room for improvement")
            insights.append("• Good foundation for growth and development")
            insights.append("• Consistent performance across most metrics")
        elif performance_score >= 4:
            insights.append("• Average performance requiring focused improvement")
            insights.append("• Identified areas for skill development")
            insights.append("• Potential for significant growth with proper training")
        else:
            insights.append("• Performance below expectations, immediate action needed")
            insights.append("• Critical areas requiring intensive training")
            insights.append("• High potential for improvement with structured support")
        
        if lead_to_tour_rate < 20:
            insights.append("• Low lead-to-tour conversion suggests lead quality issues")
        elif lead_to_tour_rate > 50:
            insights.append("• Excellent lead qualification and engagement skills")
        
        if tour_to_app_rate < 30:
            insights.append("• Tour presentation skills need enhancement")
        elif tour_to_app_rate > 70:
            insights.append("• Exceptional tour-to-application conversion")
        
        if avg_sale < 1000:
            insights.append("• Low average sale value indicates pricing or value proposition issues")
        elif avg_sale > 5000:
            insights.append("• High-value sales expertise demonstrated")
        
        return "\n".join(insights)

    def _generate_recommendations(self, performance_score: float, lead_to_tour_rate: float, tour_to_app_rate: float, avg_sale: float) -> str:
        """Generate strategic recommendations based on performance"""
        recommendations = []
        
        if performance_score < 6:
            recommendations.append("• Implement intensive sales training program")
            recommendations.append("• Assign mentor for one-on-one coaching")
            recommendations.append("• Set up daily performance tracking")
        
        if lead_to_tour_rate < 25:
            recommendations.append("• Improve lead qualification process")
            recommendations.append("• Enhance initial contact scripts")
            recommendations.append("• Focus on lead nurturing strategies")
        
        if tour_to_app_rate < 40:
            recommendations.append("• Strengthen tour presentation skills")
            recommendations.append("• Improve objection handling techniques")
            recommendations.append("• Enhance value proposition delivery")
        
        if avg_sale < 2000:
            recommendations.append("• Upselling and cross-selling training")
            recommendations.append("• Value-based pricing strategies")
            recommendations.append("• Premium product positioning")
        
        if performance_score >= 8:
            recommendations.append("• Share best practices with team")
            recommendations.append("• Consider leadership development")
            recommendations.append("• Set stretch goals for continued growth")
        
        recommendations.append("• Regular performance review meetings")
        recommendations.append("• Continuous learning and development")
        recommendations.append("• Goal setting and progress tracking")
        
        return "\n".join(recommendations)

    def _generate_gemini_analysis(self, prompt: str) -> str:
        """Generate analysis using Gemini API"""
        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            print(f"Gemini API error: {e}")
            return f"Analysis could not be generated due to: {str(e)}"

    def analyze_individual_performance(self, data: pd.DataFrame, rep_id: str) -> Dict[str, Any]:
        """Analyze individual sales representative performance"""
        try:
            # Check if we have data for this rep
            # Ensure rep_id is string for comparison
            data['rep_id'] = data['rep_id'].astype(str)
            rep_data = data[data['rep_id'] == str(rep_id)]
            if rep_data.empty:
                return {"error": f"No data found for representative {rep_id}"}

            # Calculate basic metrics
            total_sales = rep_data['amount'].sum()
            total_transactions = len(rep_data)
            avg_sale = total_sales / total_transactions if total_transactions > 0 else 0

            # Calculate additional metrics if available
            total_leads = rep_data['lead_taken'].sum() if 'lead_taken' in rep_data.columns else 0
            total_tours = rep_data['tours_booked'].sum() if 'tours_booked' in rep_data.columns else 0
            total_applications = rep_data['applications'].sum() if 'applications' in rep_data.columns else 0
            total_revenue_confirmed = rep_data['revenue_confirmed'].sum() if 'revenue_confirmed' in rep_data.columns else 0
            total_revenue_pending = rep_data['revenue_pending'].sum() if 'revenue_pending' in rep_data.columns else 0

            lead_to_tour_rate = (total_tours / total_leads * 100) if total_leads > 0 else 0
            tour_to_app_rate = (total_applications / total_tours * 100) if total_tours > 0 else 0
            lead_to_app_rate = (total_applications / total_leads * 100) if total_leads > 0 else 0

            avg_tours_per_lead = rep_data['tours_per_lead'].mean() if 'tours_per_lead' in rep_data.columns else 0
            avg_apps_per_tour = rep_data['apps_per_tour'].mean() if 'apps_per_tour' in rep_data.columns else 0
            avg_deal_value = rep_data['avg_deal_value_30_days'].mean() if 'avg_deal_value_30_days' in rep_data.columns else 0
            avg_close_rate = rep_data['avg_close_rate_30_days'].mean() if 'avg_close_rate_30_days' in rep_data.columns else 0

            # Try Gemini API first, fall back to local analysis
            if self.api_available:
                try:
                    prompt = f"""
                    Analyze the sales performance of representative {rep_id} based on the following comprehensive data:
                    
                    Basic Performance:
                    - Total Sales: ${total_sales:,.2f}
                    - Total Transactions: {total_transactions}
                    - Average Sale Value: ${avg_sale:,.2f}
                    
                    Revenue Performance:
                    - Total Sales: ${total_sales:,.2f}
                    - Confirmed Revenue: ${total_revenue_confirmed:,.2f}
                    - Pending Revenue: ${total_revenue_pending:,.2f}
                    
                    Lead Generation & Conversion:
                    - Total Leads Generated: {total_leads}
                    - Total Tours Booked: {total_tours}
                    - Total Applications: {total_applications}
                    - Lead to Tour Rate: {lead_to_tour_rate:.1f}%
                    - Tour to Application Rate: {tour_to_app_rate:.1f}%
                    - Lead to Application Rate: {lead_to_app_rate:.1f}%

                    Performance Metrics:
                    - Average Tours per Lead: {avg_tours_per_lead:.2f}
                    - Average Applications per Tour: {avg_apps_per_tour:.2f}
                    - Average Deal Value (30 days): ${avg_deal_value:,.2f}
                    - Average Close Rate (30 days): {avg_close_rate:.1f}%
                    
                    Please provide a comprehensive analysis including:
                    1. Overall performance assessment and ranking
                    2. Key strengths and competitive advantages
                    3. Areas for improvement and development opportunities
                    4. Specific actionable recommendations for:
                        - Lead generation optimization
                        - Conversion rate improvement
                        - Revenue growth strategies
                        - Skill development priorities
                    5. Performance rating (1-10 scale) with justification
                    6. Comparison to industry benchmarks (if applicable)

                    Format your response as a detailed, professional sales performance analysis report.
                    """

                    analysis = self._generate_gemini_analysis(prompt)

                    return {
                        "rep_id": rep_id,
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
                    print(f"Gemini API error: {e}")
                    self.api_available = False
                    # Fall back to local analysis
                    return self._generate_local_analysis(data, rep_id, "individual")
            else:
                # Use local analysis
                return self._generate_local_analysis(data, rep_id, "individual")

        except Exception as e:
            return {"error": f"Error analyzing individual performance: {str(e)}"}

    def analyze_team_performance(self, data: pd.DataFrame) -> Dict[str, Any]:
        """Analyze overall team performance"""
        try:
            # Calculate team metrics
            total_sales = data['amount'].sum()
            total_transactions = len(data)
            unique_reps = data['rep_id'].nunique()
            avg_sale = total_sales / total_transactions if total_transactions > 0 else 0

            # Calculate additional metrics if available
            total_leads = data['lead_taken'].sum() if 'lead_taken' in data.columns else 0
            total_tours = data['tours_booked'].sum() if 'tours_booked' in data.columns else 0
            total_applications = data['applications'].sum() if 'applications' in data.columns else 0
            total_revenue_confirmed = data['revenue_confirmed'].sum() if 'revenue_confirmed' in data.columns else 0
            total_revenue_pending = data['revenue_pending'].sum() if 'revenue_pending' in data.columns else 0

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

            # Try Gemini API first, fall back to local analysis
            if self.api_available:
                try:
                    prompt = f"""
                    Analyze the overall sales team performance based on the following comprehensive data:
                    
                    Team Overview:
                    - Total Team Sales: ${total_sales:,.2f}
                    - Total Transactions: {total_transactions:,}
                    - Active Representatives: {unique_reps}
                    - Average Sale Value: ${avg_sale:,.2f}
                    - Period: {date_range}
                    
                    Revenue Performance:
                    - Total Sales: ${total_sales:,.2f}
                    - Confirmed Revenue: ${total_revenue_confirmed:,.2f}
                    - Pending Revenue: ${total_revenue_pending:,.2f}
                    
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
                    4. Specific actionable recommendations for:
                        - Team training and development
                        - Process optimization
                        - Performance management
                        - Goal setting and motivation
                    5. Team performance rating (1-10 scale) with justification
                    6. Comparison to industry benchmarks (if applicable)
                    7. Strategic recommendations for growth

                    Format your response as a detailed, professional team performance analysis report.
                    """

                    analysis = self._generate_gemini_analysis(prompt)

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
                    print(f"Gemini API error: {e}")
                    self.api_available = False
                    # Fall back to local analysis
                    return self._generate_local_analysis(data, None, "team")
            else:
                # Use local analysis
                return self._generate_local_analysis(data, None, "team")

        except Exception as e:
            return {"error": f"Error analyzing team performance: {str(e)}"}

    def analyze_performance_trends(self, data: pd.DataFrame, time_period: str = "monthly") -> Dict[str, Any]:
        """Analyze sales performance trends"""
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

            # Try Gemini API first, fall back to local analysis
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
                    5. Strategic recommendations for:
                        - Capitalizing on positive trends
                        - Addressing negative trends
                        - Future planning and goal setting
                    6. Risk factors and mitigation strategies

                    Format your response as a detailed trend analysis report.
                    """

                    analysis = self._generate_gemini_analysis(prompt)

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
                    print(f"Gemini API error: {e}")
                    self.api_available = False
                    # Fall back to local analysis
                    return self._generate_local_analysis(data, None, "trends")
            else:
                # Use local analysis
                return self._generate_local_analysis(data, None, "trends")

        except Exception as e:
            return {"error": f"Error analyzing performance trends: {str(e)}"}
