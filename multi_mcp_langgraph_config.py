import asyncio
import yaml
import json
import logging
from typing import List
from typing_extensions import TypedDict
from typing import Annotated
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import AnyMessage, add_messages
from langgraph.checkpoint.memory import MemorySaver
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_core.messages import HumanMessage

# --- Setup Logging ---
logging.basicConfig(
    level=logging.INFO,
    format='[%(asctime)s] %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)

# --- Load YAML Config ---
with open("langgraph_config.yaml", "r") as f:
    config_yaml = yaml.safe_load(f)

# --- MCP Client Setup ---
client = MultiServerMCPClient({
    "common": {"command": "python", "args": ["common.py"], "transport": "stdio"},
    "atlas": {"command": "python", "args": ["atlas.py"], "transport": "stdio"}
})

# --- Define State ---
class State(TypedDict):
    messages: Annotated[List[AnyMessage], add_messages]
    payload: dict

import re

def eval_placeholders(args, state, human_input=None):
    def resolve(value):
        if isinstance(value, str):
            if value == "$human_input":
                return human_input

            if value.startswith("$"):
                try:
                    expr = value[1:]  # remove leading $
                    obj = state

                    # Split by dot but handle list indices
                    parts = re.split(r'\.(?![^\[]*\])', expr)  # split on dots not inside []

                    for part in parts:
                        # Match dict key with optional list index
                        match = re.match(r'(\w+)(\[(\-?\d+)\])?', part)
                        if not match:
                            raise ValueError(f"Cannot parse part: {part}")
                        key, _, index = match.groups()

                        # Access dict key or attribute
                        if isinstance(obj, dict):
                            obj = obj[key]
                        else:
                            obj = getattr(obj, key)  # access attribute if not dict

                        # Apply list index if present
                        if index is not None:
                            obj = obj[int(index)]

                    return obj
                except Exception:
                    return value  # fallback
            return value
        elif isinstance(value, dict):
            return {k: resolve(v) for k, v in value.items()}
        elif isinstance(value, list):
            return [resolve(v) for v in value]
        else:
            return value

    return resolve(args)



# --- Dynamic Stage Node Creation ---
async def create_graph(common_session, atlas_session):
    graph_builder = StateGraph(State)
    
    for stage in config_yaml["stages"]:
        name = stage["name"]
        
        nodes = stage.get("nodes", [])
        
        async def node_func(state: State, nodes=nodes, stage_name=name):
            human_input = None

            logger.info(f"--- Executing Stage: {stage_name} ---")

            for node in nodes:
                tool_full = node["tool"]
                server_name, tool_name = tool_full.split(".")
                
                if tool_name == "extract_answer":
                    human_input = input("Human Answer: ")
                
                args = eval_placeholders(node.get("args", {}), state, human_input)
                
                session = common_session if server_name == "common" else atlas_session
                logger.info(f"Calling tool '{tool_name}' via MCP '{server_name}'")
                
                result = await session.call_tool(tool_name, args)
                
                
                    

                # Attempt to parse JSON from result
                try:
                    if isinstance(result.content, list) and len(result.content) > 0:
                        parsed = json.loads(result.content[0].text)
                        state["payload"].update(parsed)
                        # logger.info(f"Tool '{tool_name}' returned: ")
                except Exception:
                    state["payload"][tool_name] = result.content
                    logger.warning(f"Tool '{tool_name}' returned non-JSON content, storing raw:")
                if tool_name == "clarify_question":
                    question = state['payload']['missing_info_question']
                    logger.info(f"Pls provide this info \n '{question}' ")
            return state
        
        graph_builder.add_node(name, node_func)

    # Connect nodes sequentially
    previous = START
    for stage in config_yaml["stages"]:
        current = stage["name"]
        # logger.info(f"--- Executing Stage: {name} ---")
        graph_builder.add_edge(previous, current)
        previous = current
    graph_builder.add_edge(previous, END)
    
    return graph_builder.compile(checkpointer=MemorySaver())

# --- Main Loop ---
async def main():
    async with client.session("common") as common, client.session("atlas") as atlas:
        agent = await create_graph(common, atlas)
        

        
        msg = input("User: ")
        state = {
            "messages": [],
            "payload": {
                "ticket_id": "T123",
                "customer_name": "Alice",
                "priority": 5,
                "email": "alice@example.com",
                "query": msg
            }
        }
        state["messages"].append(HumanMessage(content=msg))

        logger.info("Starting agent execution...")
        state = await agent.ainvoke(state, config={"configurable": {"thread_id": 1234}})
        logger.info("Agent execution completed.")
        logger.info(f"Final State Payload: {state['payload']}")

        # Save to file
        with open("data.json", "w") as json_file:
            json.dump(state['payload'], json_file, indent=4)
        logger.info("Final state saved to data.json")

if __name__ == "__main__":
    asyncio.run(main())
