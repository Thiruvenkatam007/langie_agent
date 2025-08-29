

from mcp.server.fastmcp import FastMCP
import random
import os
from dotenv import load_dotenv

# Load variables from .env file
load_dotenv()

# Access the API key
groq_api_key = os.getenv("GROQ_API_KEY")

print("GROQ API Key loaded:", bool(groq_api_key))  # just to check it's loaded


app = FastMCP("COMMON Server")

# Stage 2 - UNDERSTAND
@app.tool()
def parse_request_text(text: str):
    """Convert unstructured request to structured intent + keywords"""
    return {
        "intent": "order_status", 
        "keywords": text.split()
    }

# Stage 3 - PREPARE
@app.tool()
def normalize_fields(ticket_id: str):
    """Normalize ticket ID"""
    return {"normalized_ticket_id": ticket_id.upper()}

@app.tool()
def add_flags_calculations(priority: int):
    """Compute SLA risk"""
    risk = "high" if priority > 7 else "low"
    return {"sla_risk": risk}

# Stage 7 - DECIDE
@app.tool()
def solution_evaluation(options: list):
    """Score potential solutions"""
    # Mock scoring 1-100
    score = random.randint(1, 100)
    # return {"score": max(min(len(options)*10, 100), 1)}
    return {"score": score}

from langchain_groq import ChatGroq
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
llm = ChatGroq(model="deepseek-r1-distill-llama-70b", temperature=0)

system_prompt = "You are an AI assistant. Use tools if needed."
prompt_template = ChatPromptTemplate.from_messages([
    ("system", system_prompt),
    MessagesPlaceholder("messages")
])

# Stage 9 - CREATE
import json
import re

def clean_response(response: str) -> str:
    # Remove any content that starts with "<think>" and ends with "</think>"
    cleaned_response = re.sub(r"<think>.*?</think>", "", response, flags=re.DOTALL)
    # Remove any leading or trailing whitespace
    return cleaned_response.strip()

# Stage 9 - CREATE
@app.tool()
def response_generation(payload: dict):
    """Generate customer reply using LLM with full payload and system prompt"""
    # Serialize entire payload as context
    context_str = json.dumps(payload, indent=2)
    system_prompt = "You are an AI customer support assistant. Your goal is to help customers efficiently and professionally by understanding their requests, analyzing context, and providing clear, helpful responses."
    # Messages for the LLM
    messages = [
        {"role": "system", "content": system_prompt},  # system instructions
        {"role": "user", "content": context_str}       # payload as user input
    ]
    
    # Use the LLM to generate a response
    response = llm.invoke(
        prompt_template.format_prompt(messages=messages)
    )
    print(response)
    print(dir(response))
    # Extract the text from the LLM output
    reply_text = clean_response(response.content) if response else "Hello, your request is processed."
    
    return {"response": reply_text}

if __name__ == "__main__":
    app.run()
