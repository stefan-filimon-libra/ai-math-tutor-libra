"""Core agent orchestration.
The agent coordinates communication between
the conversation context and the language model."""

import json
import logging

from embeddings_client import EmbeddingsClient
from config import CONVERSATION_TOKEN_LIMIT

logger = logging.getLogger(__name__)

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
                msg = f"Eroare: Tool-ul '{tool_name}' nu a fost găsit."
                logger.error(msg)
                results.append({"role": "tool", "tool_call_id": tool_id, "content": msg})
                continue

            try:
                arguments = json.loads(arguments_str)
            except Exception as e:
                msg = f"Eroare de sintaxă JSON pentru tool-ul '{tool_name}': {str(e)}"
                logger.error(msg)
                results.append({"role": "tool", "tool_call_id": tool_id, "content": msg})
                continue

            try:
                # CERINȚĂ BAREM: Înregistrați fiecare Tool Call executat
                logger.info(f"Executing Tool Call: '{tool_name}' cu argumentele: {arguments}")
                result = tool.callback(**arguments)
            except Exception as e:
                logger.error(f"Eroare la execuția tool-ului '{tool_name}': {e}", exc_info=True)
                result = f"Eroare la executia tool-ului: {e}"

            results.append(
                {"role": "tool", "tool_call_id": tool_id, "content": str(result)}
            )
        return results

    def process_message(self, user_message):
        # CERINȚĂ BAREM: Înregistrați fiecare întrebare primită de la utilizator
        logger.info(f"User Question: {user_message}")

        try:
            relevant_chunks = self.embedding_client.semantic_search(
                user_question=user_message, top_n=3, min_similarity=0.5
            )
        except Exception as e:
            relevant_chunks = []
            logger.error(f"Eroare la găsirea chunk-urilor relevante (embeddings): {e}")

        system_prompt = self.base_system_prompt

        if relevant_chunks:
            context = "\n".join(
                [f"- {chunk.get('content')}" for chunk in relevant_chunks]
            )
            user_message_enriched = (
                f"{user_message}\n\nContext relevant pentru documentație:\n{context}"
            )
        else:
            user_message_enriched = user_message

        self.context.messages[0]["content"] = system_prompt
        self.context.add_message({"role": "user", "content": user_message_enriched})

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
            logger.error(f"Eroare de rețea la apelul LLM principal: {str(e)}")
            return "A apărut o eroare la server. Te rog reîncarcă."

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
                logger.error(f"Eroare de rețea după execuția tool-urilor: {str(e)}")
                return "Am executat acțiunile solicitate, dar a picat conexiunea înainte să pot formula răspunsul final."

        self.context.add_message(message)

        try:
            if (self.context.input_tokens + self.context.output_tokens) > (
                CONVERSATION_TOKEN_LIMIT * 0.9
            ):
                logger.warning("Limita de tokeni a atins 90%. Se declanșează compresia contextului...")
                self.context.compress_context(self.llm_client, 3)
        except Exception as e:
            logger.error(f"Eroare la compresia contextului: {str(e)}")

        final_content = message.get("content", "")
        # CERINȚĂ BAREM: Înregistrați fiecare răspuns generat de model
        logger.info(f"Model Response: {final_content}")
        
        return final_content