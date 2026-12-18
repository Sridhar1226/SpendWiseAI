
from backend.agent.intent_parser import parse_intent
from backend.agent.tool_registry import execute_tool


def run_agent(message):
    if not message or not message.strip():
        return {
            "success": False,
            "response": "Please enter a message."
        }

    try:
        intent_data = parse_intent(message)
        response = execute_tool(intent_data)

        return {
            "success": True,
            "intent": intent_data["intent"],
            "response": response
        }

    except Exception as error:
        return {
            "success": False,
            "response": "Something went wrong while processing your request.",
            "error": str(error)
        }
