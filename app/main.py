from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import pandas as pd
import json
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv

from .services.cohere_service import CohereService
from .services.data_service import DataService
from .models.sales_models import SalesData, PerformanceResponse

# Load environment variables
load_dotenv()

app = FastAPI(
    title="Sales Team Performance Analysis API",
    description="A backend system that uses Cohere AI to analyze sales data and provide performance insights",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
llm_service = CohereService()
data_service = DataService()

@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Sales Team Performance Analysis API",
        "version": "1.0.0",
        "endpoints": {
            "individual_performance": "/api/rep_performance",
            "team_performance": "/api/team_performance", 
            "performance_trends": "/api/performance_trends",
            "upload_data": "/api/upload_data"
        }
    }

@app.get("/api/rep_performance")
async def get_rep_performance(rep_id: str = Query(..., description="Unique identifier for the sales representative")):
    """
    Get detailed performance analysis and feedback for a specific sales representative
    """
    try:
        # Get sales data for the specific representative
        rep_data = data_service.get_rep_data(rep_id)
        
        if rep_data.empty:
            raise HTTPException(status_code=404, detail=f"Sales representative with ID {rep_id} not found")
        
        # Generate LLM analysis
        result = llm_service.analyze_individual_performance(rep_data, rep_id)
        
        # Check if there was an error
        if "error" in result:
            return {
                "rep_id": rep_id,
                "analysis": result["error"],
                "data_summary": {
                    "total_sales": float(rep_data['amount'].sum()),
                    "total_transactions": len(rep_data),
                    "average_sale": float(rep_data['amount'].mean()),
                    "period": f"{rep_data['date'].min()} to {rep_data['date'].max()}"
                }
            }
        
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/team_performance")
async def get_team_performance():
    """
    Get overall sales team performance summary
    """
    try:
        # Get all sales data
        team_data = data_service.get_all_data()
        
        if team_data.empty:
            raise HTTPException(status_code=404, detail="No sales data found")
        
        # Generate LLM analysis
        result = llm_service.analyze_team_performance(team_data)
        
        # Check if there was an error
        if "error" in result:
            # Calculate team metrics
            total_sales = float(team_data['amount'].sum())
            total_transactions = len(team_data)
            unique_reps = team_data['rep_id'].nunique()
            average_sale = float(team_data['amount'].mean())
            
            return {
                "analysis": result["error"],
                "team_metrics": {
                    "total_sales": total_sales,
                    "total_transactions": total_transactions,
                    "unique_representatives": unique_reps,
                    "average_sale": average_sale,
                    "period": f"{team_data['date'].min()} to {team_data['date'].max()}"
                }
            }
        
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/performance_trends")
async def get_performance_trends(
    time_period: str = Query("monthly", description="Time period for analysis (daily, weekly, monthly, quarterly)")
):
    """
    Analyze sales data over specified time period to identify trends and forecast future performance
    """
    try:
        # Get all sales data
        team_data = data_service.get_all_data()
        
        if team_data.empty:
            raise HTTPException(status_code=404, detail="No sales data found")
        
        # Generate LLM analysis with trends
        result = llm_service.analyze_performance_trends(team_data, time_period)
        
        # Check if there was an error
        if "error" in result:
            # Calculate trend metrics
            trend_metrics = data_service.calculate_trend_metrics(team_data, time_period)
            
            return {
                "time_period": time_period,
                "analysis": result["error"],
                "trend_metrics": trend_metrics
            }
        
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/upload_data")
async def upload_sales_data(data: List[SalesData]):
    """
    Upload sales data to the system
    """
    try:
        # Convert to DataFrame and save
        df = pd.DataFrame([item.dict() for item in data])
        data_service.save_data(df)
        
        return {
            "message": f"Successfully uploaded {len(data)} sales records",
            "records_count": len(data)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
