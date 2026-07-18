"""Core agent orchestration.
The agent coordinates communication between
the conversation context and the language model."""

import json

from embeddings_client import EmbeddingsClient
from config import CONVERSATION_TOKEN_LIMIT


class Agent:
    def __init__(self, llm_client, context, tools=None):
        self.llm_client = llm_client
        self.context = context
        self.tools = {tool.name: tool for tool in tools} if tools else {}
        self.embedding_client = EmbeddingsClient()
        self.base_system_prompt = self.context.messages[0].get("content")

    def _handle_tool_calls(self, tool_calls):
        results = []
        for tc in tool_calls:
            tool_name = tc["function"].get("name")
            arguments_str = tc["function"].get("arguments", "{}")
            tool_id = tc.get("id")

            tool = self.tools.get(tool_name)
            if not tool:
                results.append(
                    {
                        "role": "tool",
                        "tool_call_id": tool_id,
                        "content": f"Eroare: Tool-ul '{tool_name}' nu a fost găsit.",
                    }
                )
                continue

            try:
                arguments = json.loads(arguments_str)
            except Exception as e:
                results.append(
                    {
                        "role": "tool",
                        "tool_call_id": tool_id,
                        "content": f"Eroare de sintaxă JSON: {str(e)}",
                    }
                )
                continue

            try:
                result = tool.callback(**arguments)
            except Exception as e:
                result = f"Eroare la executia tool-ului: {e}"

            results.append(
                {"role": "tool", "tool_call_id": tool_id, "content": str(result)}
            )
        return results

    def process_message(self, user_message):
        try:
            relevant_chunks = self.embedding_client.semantic_search(
                user_question=user_message, top_n=3, min_similarity=0.5
            )
        except Exception as e:
            relevant_chunks = []
            print(
                f"[ERROR] Eroare la gasirea chunk-urilor relevante in functie de embeddings: {e}"
            )

        system_prompt = self.base_system_prompt

        if relevant_chunks:
            context = "\n".join(
                [f"- {chunk.get('content')}" for chunk in relevant_chunks]
            )
            user_message = (
                f"{user_message}\n\nConext relevant pentru documentatie:\n{context}"
            )

        self.context.messages[0]["content"] = system_prompt

        self.context.add_message({"role": "user", "content": user_message})

        try:
            response = self.llm_client.generate_response(
                self.context.get_history(),
                tools=list(self.tools.values()) if self.tools else None,
            )
        except Exception as e:
            if (
                self.context.messages
                and self.context.messages[-1].get("role") == "user"
            ):
                self.context.messages.pop()
            print(f"[ERROR] Eroare de retea la apelul LLM: {str(e)}")
            return "A aparut o eroare la server. Te rog reincarca."

        message = response.get("message")
        tool_calls = message.get("tool_calls", [])

        if tool_calls:
            self.context.add_message(message)

            tool_results = self._handle_tool_calls(tool_calls)
            for result in tool_results:
                self.context.add_message(result)

            try:
                response = self.llm_client.generate_response(self.context.get_history())
                message = response.get("message")
            except Exception as e:
                print(f"[ERROR] Eroare de retea dupa executia tool-urilor: {str(e)}")
                return "Am executat acțiunile solicitate, dar a picat conexiunea înainte sa pot formula raspunsul final."

        self.context.add_message(message)

        try:
            if (self.context.input_tokens + self.context.output_tokens) > (
                CONVERSATION_TOKEN_LIMIT * 0.9
            ):
                self.context.compress_context(self.llm_client, 3)
        except Exception as e:
            print(f"[ERROR] Eroare la compresia contextului: {str(e)}")

        return message.get("content", "")
