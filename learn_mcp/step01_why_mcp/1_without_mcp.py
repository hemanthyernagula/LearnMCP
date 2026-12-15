"""Step 1a: function calling the way you already know it. No MCP here.

Everything lives in ONE program: the function, its schema, and the dispatch.
"""

import json

CUSTOMERS = {1: {"name": "Avery Stone", "company": "Northwind Retail"}}


# 1. The function.
def get_customer(customer_id: int) -> dict:
    return CUSTOMERS[customer_id]


# 2. The schema, written by hand, in the format ONE provider expects.
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_customer",
            "description": "Look up one customer by ID.",
            "parameters": {
                "type": "object",
                "properties": {"customer_id": {"type": "integer"}},
                "required": ["customer_id"],
            },
        },
    }
]

# 3. The dispatch table, which maps the name the model picks to real code.
DISPATCH = {"get_customer": get_customer}

# Pretend an LLM read TOOLS and replied with this tool call.
fake_llm_tool_call = {"name": "get_customer", "arguments": '{"customer_id": 1}'}

function = DISPATCH[fake_llm_tool_call["name"]]
arguments = json.loads(fake_llm_tool_call["arguments"])
print("Result:", function(**arguments))
