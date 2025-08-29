
from mcp.server.fastmcp import FastMCP

app = FastMCP("ATLAS Server")

# Stage 2 - UNDERSTAND
@app.tool()
def extract_entities(text: str):
    """Extract product, account, dates"""
    return {"product": "Laptop", "account_id": "ACC123"}

# Stage 3 - PREPARE
@app.tool()
def enrich_records(payload: dict):
    """Add SLA, historical ticket info"""
    payload["sla_days"] = 2
    payload["history_count"] = 5
    return payload

# Stage 4 - ASK
@app.tool()
def clarify_question(payload: dict):
    """Ask human for missing info"""
    payload["clarification_needed"] = True
    question = "What is the date of the issue?"
    # print("Missing info/Clarifying question : {question}")
    payload['missing_info_question'] = question
    return payload

# Stage 5 - WAIT
@app.tool()
def extract_answer(answer: str):
    """Capture human response"""
    return {"human_answer": answer}

# Stage 6 - RETRIEVE
@app.tool()
def knowledge_base_search(query: str):
    """Lookup KB or FAQ"""
    return {"kb_result": f"The dummy search result from FAQ and CRM vector DB or Other DBs"}

# Stage 7 - DECIDE
@app.tool()
def escalation_decision(score: int):
    """Decide if escalation is needed"""
    return {"escalate": score < 90}

# Stage 8 - UPDATE
@app.tool()
def update_ticket(payload: dict):
    payload["status"] = "updated"
    return payload

@app.tool()
def close_ticket(payload: dict):
    payload["status"] = "closed"
    return payload

# Stage 10 - DO
@app.tool()
def execute_api_calls(payload: dict):
    payload["api_calls_executed"] = True
    return payload

@app.tool()
def trigger_notifications(payload: dict):
    payload["notification_sent"] = True
    return payload

if __name__ == "__main__":
    app.run()
