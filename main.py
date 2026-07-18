"""
Application entry point.

This module provides a simple command-line
interface for interacting with the agent.
"""

from agent import Agent
from llm_client import LLMClient
from conversation_context import ConversationContext
from tools.tools import tools
from embedding_generator import generate_and_save_embeddings

def main():
    context = ConversationContext()

    generate_and_save_embeddings()

    llm_client = LLMClient()

    agent = Agent(llm_client, context, tools=tools)

    print("AI Assistant started. Type 'exit' to quit.")

    while True:
        user_input = input(
            "\nYou: "
        )

        if user_input.lower() == "exit":
            break
        
        response = agent.process_message(user_input)

        context.track_output_tokens(response)

        print(f"\nAI: {response}")
        context.show_current_context_tokens()


if __name__ == "__main__":
    main()
