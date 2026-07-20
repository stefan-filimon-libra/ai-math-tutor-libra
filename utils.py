"""
File that holds the utility methods.
"""

import tiktoken
import logging

from tools.tool import Tool

logger = logging.getLogger(__name__)

def count_tokens(text):
    try:
        codare = tiktoken.get_encoding("cl100k_base")
        nr_tokens = len(codare.encode(text))
    except Exception as e:
        logger.error(f"Eroare la utilizarea modelului de token encoding: {e}.")
        nr_tokens = 0
    return nr_tokens


def _tool_to_dict(tool: Tool):
    return {
        "type": "function",
        "function": {
            "name": tool.name,
            "description": tool.description,
            "parameters": tool.parameters,
        },
    }
