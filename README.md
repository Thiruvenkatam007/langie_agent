# LangGraph Agent Configuration

This repository contains the configuration and implementation for a LangGraph agent designed to handle customer support tickets. The system is composed of multiple components that work together to process customer requests, extract relevant information, and generate appropriate responses.

## Files Overview

### 1. `langgraph_config.yaml`

This YAML file defines the configuration for the LangGraph agent. It specifies the input schema, stages, and the tools to be used in each stage.

#### Input Schema

The input schema defines the structure of the data that the agent expects to receive. It includes fields for customer name, email, query, priority, and ticket ID.

#### Stages

The configuration is divided into several stages, each with a specific purpose:

- **Intake**: Initial stage where the agent receives the customer request.
- **Understand**: The agent parses the request text and extracts entities.
- **Prepare**: The agent normalizes fields, enriches records, and adds flags and calculations.
- **Ask**: The agent clarifies any missing information with the customer.
- **Wait**: The agent waits for the customer's response.
- **Retrieve**: The agent searches the knowledge base for relevant information.
- **Decide**: The agent evaluates potential solutions and decides if escalation is needed.
- **Update**: The agent updates the ticket status.
- **Create**: The agent generates a response for the customer.
- **Do**: The agent executes API calls and triggers notifications.
- **Complete**: The final stage where the agent completes the process.

### 2. `atlas.py`

This Python script defines the tools and functions used by the LangGraph agent. It includes functions for extracting entities, enriching records, clarifying questions, capturing human responses, searching the knowledge base, deciding on escalation, updating and closing tickets, executing API calls, and triggering notifications.

### 3. `common.py`

This Python script defines common tools and functions used by the LangGraph agent. It includes functions for parsing request text, normalizing fields, adding flags and calculations, evaluating solutions, and generating responses using a language model.

### 4. `multi_mcp_langgraph_config.py`

This Python script sets up the LangGraph agent using the configuration defined in `langgraph_config.yaml`. It includes functions for evaluating placeholders, creating the graph, and running the main loop.

## Getting Started

To get started with the LangGraph agent, follow these steps:

1. **Install Dependencies**: Ensure you have the necessary dependencies installed. You can use the following command to install the required packages:

    ```bash
    pip install -r requirements.txt
    ```
2. **Run the MCP server** : Ensure run the `common.py` and `atlas.py` scripts to intitate the MCP servers.
    ```bash
    python common.py
    ```
    ```bash
    python atlas.py
    ```
2. **Run the Agent**: Execute the `multi_mcp_langgraph_config.py` script to start the LangGraph agent:

    ```bash
    python multi_mcp_langgraph_config.py
    ```

3. **Interact with the Agent**: Once the agent is running, you can interact with it by providing customer requests. The agent will process the requests and generate appropriate responses.

## Conclusion

This repository provides a comprehensive configuration and implementation for a LangGraph agent designed to handle customer support tickets. The system is modular and can be easily extended to include additional stages and tools as needed.