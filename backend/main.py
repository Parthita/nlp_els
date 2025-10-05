from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
import uuid
from datetime import datetime

from nlp_parser import NLPParser
from schema_service import SchemaService
from query_generator import QueryGenerator
from context_manager import ContextManager
from siem_connector import SIEMConnector
from response_formatter import ResponseFormatter

app = FastAPI(title="SIEM NL Query Middleware", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Dependency containers
nlp_parser = NLPParser()
context_manager = ContextManager()
response_formatter = ResponseFormatter()

# Models
class ConnectRequest(BaseModel):
    wazuh_url: str
    auth_type: str = Field(..., pattern="^(basic|api_key|token)$")
    credentials: Dict[str, str]

class ConnectResponse(BaseModel):
    session_token: str
    allowed_actions: List[str]
    index_whitelist: List[str]

class ChatRequest(BaseModel):
    session_token: str
    nl_query: str

class ChatResponse(BaseModel):
    dsl: Dict[str, Any]
    human_readable: str
    clarification: Optional[str] = None
    estimated_count: Optional[int] = None
    suggestions: List[str]

class FetchSampleRequest(BaseModel):
    session_token: str
    dsl: Dict[str, Any]
    limit: int = 100

class FetchLogsRequest(BaseModel):
    session_token: str
    dsl: Dict[str, Any]
    limit: int = 1000
    mode: str = Field("paginated", pattern="^(paginated|download)$")

class ReportRequest(BaseModel):
    session_token: str
    report_request: Dict[str, Any]

class ReportResponse(BaseModel):
    summary_text: str
    tables: List[Dict[str, Any]]
    chart_data: List[Dict[str, Any]]

class ClarifyRequest(BaseModel):
    session_token: str
    nl_query: str

class ClarifyResponse(BaseModel):
    options: List[Dict[str, Any]]

# Endpoints
@app.post("/connect", response_model=ConnectResponse)
async def connect(req: ConnectRequest):
    """Establish connection to Wazuh/Elastic SIEM"""
    try:
        # Create SIEM connector
        connector = SIEMConnector(
            url=req.wazuh_url,
            auth_type=req.auth_type,
            credentials=req.credentials
        )
        
        # Test connection
        if not await connector.test_connection():
            raise HTTPException(status_code=401, detail="Authentication failed")
        
        # Fetch schema and available indices
        schema_service = SchemaService(connector)
        await schema_service.load_schema()
        
        # Generate session token
        session_token = str(uuid.uuid4())
        
        # Store session
        context_manager.create_session(
            session_token,
            connector,
            schema_service
        )
        
        return ConnectResponse(
            session_token=session_token,
            allowed_actions=["query", "aggregate", "search", "export"],
            index_whitelist=schema_service.get_available_indices()
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    """Process natural language query and generate DSL"""
    try:
        # Get session
        session = context_manager.get_session(req.session_token)
        if not session:
            raise HTTPException(status_code=401, detail="Invalid session token")
        
        connector = session["connector"]
        schema_service = session["schema_service"]
        
        # Parse NL query
        parsed = await nlp_parser.parse(req.nl_query, schema_service)
        
        # Check ambiguity
        if parsed.get("ambiguity_score", 0) > 0.7:
            return ChatResponse(
                dsl={},
                human_readable="",
                clarification=parsed.get("clarification_prompt"),
                estimated_count=None,
                suggestions=parsed.get("suggestions", [])
            )
        
        # Generate DSL
        query_gen = QueryGenerator(schema_service)
        dsl = query_gen.generate(parsed)
        
        # Validate DSL
        validated_dsl = query_gen.validate_dsl(dsl)
        
        # Get estimated count
        estimated_count = await connector.estimate_count(validated_dsl)
        
        # Generate human-readable interpretation
        human_readable = query_gen.explain_dsl(validated_dsl, parsed)
        
        # Generate suggestions
        suggestions = query_gen.generate_suggestions(parsed, schema_service)
        
        # Store in context
        context_manager.update_context(req.session_token, {
            "last_query": req.nl_query,
            "last_dsl": validated_dsl,
            "last_parsed": parsed
        })
        
        return ChatResponse(
            dsl=validated_dsl,
            human_readable=human_readable,
            clarification=None,
            estimated_count=estimated_count,
            suggestions=suggestions
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/fetch-sample")
async def fetch_sample(req: FetchSampleRequest):
    """Fetch sample rows from query"""
    try:
        session = context_manager.get_session(req.session_token)
        if not session:
            raise HTTPException(status_code=401, detail="Invalid session token")
        
        connector = session["connector"]
        schema_service = session["schema_service"]
        
        # Validate DSL
        query_gen = QueryGenerator(schema_service)
        validated_dsl = query_gen.validate_dsl(req.dsl)
        
        # Limit sample size
        validated_dsl["size"] = min(req.limit, 100)
        
        # Execute query
        results = await connector.execute_query(validated_dsl)
        
        # Format as table
        table = response_formatter.format_table(results)
        
        return {"data": table, "total": results.get("hits", {}).get("total", {}).get("value", 0)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/fetch-logs")
async def fetch_logs(req: FetchLogsRequest):
    """Fetch logs with pagination or download"""
    try:
        session = context_manager.get_session(req.session_token)
        if not session:
            raise HTTPException(status_code=401, detail="Invalid session token")
        
        connector = session["connector"]
        schema_service = session["schema_service"]
        
        # Validate DSL
        query_gen = QueryGenerator(schema_service)
        validated_dsl = query_gen.validate_dsl(req.dsl)
        
        # Limit log fetch
        validated_dsl["size"] = min(req.limit, 10000)
        
        # Execute query
        results = await connector.execute_query(validated_dsl)
        
        if req.mode == "download":
            # Format as CSV
            csv_data = response_formatter.format_csv(results)
            return {"format": "csv", "data": csv_data}
        else:
            # Format as JSON table
            table = response_formatter.format_table(results)
            return {
                "data": table,
                "total": results.get("hits", {}).get("total", {}).get("value", 0),
                "page_size": validated_dsl["size"]
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/report", response_model=ReportResponse)
async def report(req: ReportRequest):
    """Generate comprehensive report"""
    try:
        session = context_manager.get_session(req.session_token)
        if not session:
            raise HTTPException(status_code=401, detail="Invalid session token")
        
        connector = session["connector"]
        schema_service = session["schema_service"]
        
        # Parse report request
        report_type = req.report_request.get("type", "summary")
        time_range = req.report_request.get("time_range", "24h")
        
        # Generate queries for report
        query_gen = QueryGenerator(schema_service)
        queries = query_gen.generate_report_queries(report_type, time_range)
        
        # Execute queries
        results = []
        for q in queries:
            result = await connector.execute_query(q)
            results.append(result)
        
        # Format report
        summary_text = response_formatter.generate_summary(results, report_type)
        tables = response_formatter.format_multiple_tables(results)
        chart_data = response_formatter.generate_chart_data(results)
        
        return ReportResponse(
            summary_text=summary_text,
            tables=tables,
            chart_data=chart_data
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/clarify", response_model=ClarifyResponse)
async def clarify(req: ClarifyRequest):
    """Get disambiguation options for ambiguous query"""
    try:
        session = context_manager.get_session(req.session_token)
        if not session:
            raise HTTPException(status_code=401, detail="Invalid session token")
        
        schema_service = session["schema_service"]
        
        # Parse and get options
        options = await nlp_parser.get_clarification_options(req.nl_query, schema_service)
        
        return ClarifyResponse(options=options)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health():
    """Health check endpoint"""
    return {"status": "healthy", "timestamp": datetime.utcnow().isoformat()}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)