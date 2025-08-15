from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime

class SalesData(BaseModel):
    """Model for individual sales record"""
    rep_id: str = Field(..., description="Unique identifier for sales representative")
    date: datetime = Field(..., description="Date of the sale")
    amount: float = Field(..., description="Sale amount")
    product: str = Field(..., description="Product sold")
    region: str = Field(..., description="Sales region")
    customer_type: Optional[str] = Field(None, description="Type of customer")
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

class PerformanceResponse(BaseModel):
    """Model for performance analysis response"""
    rep_id: Optional[str] = None
    analysis: str = Field(..., description="LLM-generated performance analysis")
    metrics: Dict[str, Any] = Field(..., description="Performance metrics")
    recommendations: List[str] = Field(default_factory=list, description="Actionable recommendations")
    
class TeamPerformanceResponse(BaseModel):
    """Model for team performance response"""
    analysis: str = Field(..., description="LLM-generated team analysis")
    team_metrics: Dict[str, Any] = Field(..., description="Team performance metrics")
    top_performers: List[Dict[str, Any]] = Field(default_factory=list, description="Top performing representatives")
    
class TrendAnalysisResponse(BaseModel):
    """Model for trend analysis response"""
    time_period: str = Field(..., description="Analysis time period")
    analysis: str = Field(..., description="LLM-generated trend analysis")
    trend_metrics: Dict[str, Any] = Field(..., description="Trend metrics and forecasts")
