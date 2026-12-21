# AtmosIQ – Multi-Agent Air Quality Intelligence System

AtmosIQ is an AI-powered air quality monitoring and analytics platform that combines real-world environmental data with multi-agent intelligence. It enables users to explore air quality measurements for locations across India through natural-language conversations and interactive visualizations.

The application integrates the **OpenAQ API** to discover monitoring locations, identify pollutant sensors, and retrieve historical air quality measurements. A multi-agent architecture processes user requests, interacts with a SQL database, answers analytical questions, and generates visual insights through an interactive dashboard.

## Live Application

- **Hosted Application:** http://191.215.58.246:8080/
- **GitHub Repository:** https://github.com/Atharvayes/Pollution-monitoring-agent

## Key Features

- **OpenAQ API Integration:** Retrieves real-world air quality measurements and monitoring station information using the OpenAQ API.
- **Multi-Agent Architecture:** Uses specialized AI agents to coordinate data retrieval, database operations, conversational querying, and analytics.
- **Conversational Data Querying:** Allows users to ask questions about air quality using natural language instead of writing SQL queries.
- **SQL Database Integration:** Stores retrieved air quality measurements in a structured relational database for persistent querying and analysis.
- **Dynamic Location Selection:** Supports location-based air quality analysis by identifying available monitoring stations and their corresponding pollutant sensors.
- **Pollutant Monitoring:** Supports analysis of PM2.5 and PM10 measurements.
- **Time-Based Analysis:** Enables users to request measurements over specific periods, including the past week or past several months.
- **Interactive Dashboard:** Generates visual representations of air quality measurements, historical trends, and analytical insights.
- **AI-Powered Analytics:** Interprets user questions and generates data-driven observations from stored measurements.

## System Architecture

AtmosIQ follows a multi-agent architecture in which individual agents handle specialized responsibilities.

### 1. OpenAQ Data Integration

The application integrates with the **OpenAQ API v3**, an open REST API that provides access to publicly available air quality measurements collected from monitoring stations around the world.

The API provides access to:

- Monitoring station locations and geographical information.
- Sensor metadata and supported pollutant parameters.
- Original air quality measurements.
- Historical and aggregated measurement data.

The application uses location and sensor information to identify relevant PM2.5 and PM10 monitoring sources and retrieve measurements for the requested geographical area and time range.

API authentication is handled through an OpenAQ API key.

Official documentation: https://docs.openaq.org/

### 2. Multi-Agent Processing Architecture

The system uses specialized agents to coordinate the application's operations.

- **Data Retrieval Agent:** Interacts with the OpenAQ API to discover monitoring locations, identify relevant sensors, and retrieve air quality measurements.
- **Database Agent:** Handles structured database operations, including storing and retrieving air quality records.
- **Conversational Query Agent:** Interprets natural-language questions, identifies the required data and time range, and retrieves relevant information from the SQL database.
- **Analytics Agent:** Performs analytical operations on retrieved measurements and generates visualizations and insights for the dashboard.

The agents work together to translate user requests into data-driven results.

### 3. Database Layer

The application uses SQLAlchemy to interact with a relational database.

The database layer provides:

- Structured storage of air quality measurements.
- Persistent records for location and pollutant data.
- Querying based on geographical locations.
- Time-range-based filtering.
- Data retrieval for analytical operations.

This allows users to explore previously retrieved measurements without requiring a new API request for every analytical query.

### 4. Conversational Intelligence

Users interact with the application through a natural-language interface.

For example:

- Show PM2.5 levels in Bengaluru for the past seven days.
- Compare PM2.5 and PM10 measurements.
- Analyze air quality trends over the past month.
- Identify changes in pollution levels over a selected period.

The conversational agent interprets the request, determines the required location, pollutant, and time range, and coordinates the necessary database operations.

If essential information is missing, the system can request clarification before proceeding.

### 5. Interactive Analytics Dashboard

The analytics component transforms retrieved air quality measurements into visual insights.

The dashboard supports:

- Historical pollutant trends.
- PM2.5 and PM10 analysis.
- Time-series visualizations.
- Location-based air quality exploration.
- AI-generated analytical summaries.

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Backend Framework | FastAPI |
| AI / LLM Integration | Groq |
| LLM | Llama 3.3 70B |
| External Data Source | OpenAQ API v3 |
| Database | SQL |
| ORM | SQLAlchemy |
| Data Validation | Pydantic |
| HTTP Requests | Requests |
| Geographical Processing | Geopy |
| Frontend | HTML, CSS, JavaScript |
| Environment Management | python-dotenv |
| Application Server | Uvicorn |

## Application Workflow

1. The user submits a natural-language request specifying a location, pollutant, and time range.
2. The conversational agent interprets the request and identifies the required parameters.
3. The data retrieval agent discovers relevant OpenAQ monitoring locations and sensors.
4. The application retrieves the requested air quality measurements through the OpenAQ API.
5. The database agent stores the retrieved measurements in the SQL database.
6. The conversational query agent retrieves the required records from the database.
7. The analytics agent processes the results and generates visualizations and insights.
8. The frontend presents the response through the conversational interface and interactive dashboard.

## Getting Started

### 1. Clone the Repository

```bash
git clone https://github.com/Atharvayes/Pollution-monitoring-agent.git

cd Pollution-monitoring-agent
```

### 2. Create a Virtual Environment

**macOS / Linux**

```bash
python3 -m venv venv

source venv/bin/activate
```

**Windows**

```bash
python -m venv venv

venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install --upgrade pip

pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root.

```env
OPENAQ_API_KEY=your_openaq_api_key

GROQ_API_KEY=your_groq_api_key
```

Obtain an OpenAQ API key from:

https://explore.openaq.org/

Keep API credentials secure and never commit the `.env` file to GitHub.

### 5. Run the Application

Start the FastAPI application using Uvicorn:

```bash
uvicorn main:app --host 0.0.0.0 --port 8000
```

Replace `main:app` with the actual application module and FastAPI instance if your entry point differs.

Open the application at:

```text
http://127.0.0.1:8000
```

## Environment Configuration

The application requires the following external services:

- **OpenAQ:** Provides access to air quality monitoring data.
- **Groq:** Provides hosted LLM inference for conversational intelligence and agent orchestration.
- **SQL Database:** Provides persistent storage for air quality measurements and analytical queries.

Ensure the required API credentials and database configuration are available before starting the application.

## Future Enhancements

- Expand pollutant coverage beyond PM2.5 and PM10.
- Introduce additional temporal and geographical analytics.
- Improve agent coordination and task execution.
- Add comparative analysis across multiple cities.
- Introduce automated anomaly detection in air quality measurements.
- Improve data caching and API request management.
- Extend dashboard visualizations and reporting capabilities.

## License

Add an appropriate open-source license before distributing the project.
