# 🚀 Sales Team Performance Analysis API

A comprehensive backend system that uses **Cohere AI** to analyze sales data and provide performance insights for both individual sales representatives and overall team performance.

## 📋 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Architecture](#architecture)
- [Technologies Used](#technologies-used)
- [Setup Instructions](#setup-instructions)
- [Run Instructions](#run-instructions)
- [API Endpoints](#api-endpoints)
- [Testing](#testing)
- [Project Structure](#project-structure)
- [Business Value](#business-value)

## 🎯 Overview

This system provides a RESTful API for sales team performance analysis using Large Language Models (LLMs). It processes sales data to generate comprehensive insights, performance assessments, and actionable recommendations for sales representatives and teams.

### Key Capabilities:
- **Individual Performance Analysis**: Detailed analysis for specific sales representatives
- **Team Performance Analysis**: Overall team insights and recommendations
- **Performance Trends**: Trend analysis and forecasting capabilities
- **AI-Powered Insights**: Professional analysis using Cohere AI
- **Fallback System**: Local analysis when AI services are unavailable

## ✨ Features

### 📊 Individual Performance Analysis
- Performance scoring and assessment
- Detailed metrics analysis (leads, tours, applications, revenue)
- Conversion rate analysis
- Personalized recommendations and insights
- Representative name identification

### 👥 Team Performance Analysis
- Overall team metrics and insights
- Top performers identification
- Team conversion rates
- Strategic recommendations
- Performance benchmarking

### 📈 Performance Trends Analysis
- Monthly/quarterly trend analysis
- Growth rate calculations
- Forecasting capabilities
- Trend direction identification
- Historical performance tracking

## 🏗️ Architecture

### System Architecture
```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   FastAPI App   │    │   Cohere AI     │    │   Local Analysis│
│   (main.py)     │◄──►│   Service       │    │   Fallback      │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Data Service  │    │   Sales Data    │    │   Performance   │
│   (CSV/JSON)    │    │   Processing    │    │   Metrics       │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

### Data Flow
1. **Data Ingestion**: CSV/JSON sales data loaded into the system
2. **Data Processing**: Pandas-based data manipulation and validation
3. **Analysis Generation**: Cohere AI generates comprehensive insights
4. **Fallback System**: Local analysis when AI is unavailable
5. **API Response**: Structured JSON responses with analysis and metrics

## 🛠️ Technologies Used

### Backend Framework
- **FastAPI**: Modern, fast web framework for building APIs
- **Uvicorn**: ASGI server for running FastAPI applications
- **Pydantic**: Data validation and settings management

### Data Processing
- **Pandas**: Data manipulation and analysis
- **NumPy**: Numerical computing
- **Python-dotenv**: Environment variable management

### AI/LLM Integration
- **Cohere AI**: Primary LLM for analysis generation
  - Model: `command-r-plus`
  - Free tier: 5 requests/minute, 100 requests/day
- **Local Analysis Engine**: Fallback system for offline operation

### Development & Testing
- **Postman Collection**: API testing and documentation
- **Virtual Environment**: Python venv for dependency isolation

## 🚀 Setup Instructions

### Prerequisites
- Python 3.8 or higher
- pip (Python package installer)
- Git (for cloning the repository)

### Step 1: Clone the Repository
```bash
git clone <repository-url>
cd evaluation_HE
```

### Step 2: Create Virtual Environment
```bash
# Windows
python -m venv sales_analysis_env
sales_analysis_env\Scripts\activate

# macOS/Linux
python3 -m venv sales_analysis_env
source sales_analysis_env/bin/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Configure Environment Variables
Create a `.env` file in the project root (optional):
```env
COHERE_API_KEY=your_cohere_api_key_here
```

**Note**: The system is pre-configured with a Cohere API key for immediate use.

### Step 5: Prepare Data
The system automatically loads sales data from `sales_performance_data.csv`. Ensure this file is present in the project root.

## ▶️ Run Instructions

### Start the Server
```bash
python start_server.py
```

The server will start on `http://localhost:8000` with the following features:
- ✅ Cohere AI integration
- ✅ Automatic data loading
- ✅ API documentation
- ✅ Interactive testing interface

### Access Points
- **API Server**: http://localhost:8000
- **Interactive Documentation**: http://localhost:8000/docs
- **Alternative Documentation**: http://localhost:8000/redoc
- **API Root**: http://localhost:8000/

### Stop the Server
Press `Ctrl+C` in the terminal to stop the server.

## 📡 API Endpoints

### 1. Individual Sales Representative Performance
```http
GET /api/rep_performance?rep_id={rep_id}
```

**Parameters:**
- `rep_id` (required): Unique identifier for the sales representative

**Response:**
```json
{
  "rep_id": "173",
  "rep_name": "Alina Victor",
  "analysis": "Comprehensive performance analysis...",
  "metrics": {
    "total_sales": 684187.0,
    "total_transactions": 165,
    "average_sale": 4146.59,
    "lead_to_tour_rate": 7.4,
    "tour_to_app_rate": 57.6,
    "lead_to_app_rate": 4.3
  }
}
```

### 2. Overall Team Performance
```http
GET /api/team_performance
```

**Response:**
```json
{
  "analysis": "Team performance analysis...",
  "team_metrics": {
    "total_sales": 3863232.0,
    "total_transactions": 2536,
    "unique_representatives": 69,
    "average_sale": 1523.36,
    "period": "2022-07-26 to 2022-11-16"
  }
}
```

### 3. Performance Trends
```http
GET /api/performance_trends?time_period={period}
```

**Parameters:**
- `time_period` (optional): "daily", "weekly", "monthly", "quarterly" (default: "monthly")

**Response:**
```json
{
  "analysis": "Trend analysis...",
  "trend_metrics": {
    "time_period": "monthly",
    "total_periods": 4,
    "total_sales": 3863232.0,
    "growth_rate": 15.2,
    "trend_direction": "increasing"
  }
}
```

## 🧪 Testing

### Using Postman Collection
Import the provided `Sales_Analysis_API.postman_collection.json` file into Postman for easy API testing.

### Using cURL
```bash
# Test individual performance
curl "http://localhost:8000/api/rep_performance?rep_id=173"

# Test team performance
curl "http://localhost:8000/api/team_performance"

# Test performance trends
curl "http://localhost:8000/api/performance_trends?time_period=monthly"
```

### Using PowerShell (Windows)
```powershell
# Test individual performance
Invoke-RestMethod -Uri "http://localhost:8000/api/rep_performance?rep_id=173" -Method GET

# Test team performance
Invoke-RestMethod -Uri "http://localhost:8000/api/team_performance" -Method GET
```

## 📁 Project Structure

```
evaluation_HE/
├── 📄 start_server.py              # Server startup script
├── 📄 requirements.txt             # Python dependencies
├── 📄 README.md                    # Project documentation
├── 📄 sales_performance_data.csv   # Original data source
├── 📄 Sales_Analysis_API.postman_collection.json  # API testing collection
├── 📁 app/                         # Main application
│   ├── 📄 main.py                  # FastAPI application
│   ├── 📁 models/                  # Data models
│   │   └── 📄 sales_models.py      # Pydantic models
│   └── 📁 services/                # Business logic
│       ├── 📄 data_service.py      # Data handling and processing
│       ├── 📄 cohere_service.py    # Cohere AI integration
│       └── 📄 llm_service.py       # Local analysis fallback
├── 📁 data/                        # Processed data
│   └── 📄 sales_data.csv           # Clean data with employee names
└── 📁 sales_analysis_env/          # Virtual environment
```

## 💼 Business Value

### For Sales Managers
- **Performance Tracking**: Monitor individual and team performance metrics
- **Goal Setting**: Use insights for realistic target setting
- **Training Needs**: Identify areas requiring improvement
- **Resource Allocation**: Focus on high-potential representatives
- **Strategic Planning**: Data-driven decision making

### For Sales Representatives
- **Self-Assessment**: Understand personal performance metrics
- **Improvement Areas**: Get specific actionable recommendations
- **Goal Achievement**: Track progress toward targets
- **Skill Development**: Focus on areas needing enhancement
- **Performance Insights**: Professional analysis of strengths and weaknesses

### For Organizations
- **Data-Driven Decisions**: Comprehensive sales analytics
- **Performance Optimization**: Identify improvement opportunities
- **Resource Efficiency**: Optimize sales team allocation
- **Competitive Advantage**: AI-powered insights and recommendations

## 🔧 Configuration

### Cohere AI Settings
- **Model**: `command-r-plus`
- **Temperature**: 0.7 (balanced creativity and consistency)
- **Rate Limits**: 5 requests/minute, 100 requests/day (free tier)

### Data Processing
- **Supported Formats**: CSV, JSON
- **Data Validation**: Automatic validation and error handling
- **Performance**: Optimized for large datasets

## 🚀 Deployment

### Local Development
```bash
python start_server.py
```

### Production Deployment
1. Set up a production server (AWS, Azure, GCP, etc.)
2. Install dependencies: `pip install -r requirements.txt`
3. Configure environment variables
4. Run with production server: `uvicorn app.main:app --host 0.0.0.0 --port 8000`

## 📞 Support

For issues or questions:
1. Check the API documentation at http://localhost:8000/docs
2. Review the project structure and configuration
3. Ensure all dependencies are installed correctly
4. Verify the Cohere API key is valid

---

**Status**: ✅ **PRODUCTION READY**  
**LLM**: 🤖 **Cohere AI (command-r-plus)**  
**Fallback**: 🔄 **Local Analysis System**  
**Cost**: 🆓 **Free Tier Available**
