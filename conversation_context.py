"""
Conversation memory management.

This module is responsible for storing and retrieving
messages exchanged between the user and the AI assistant.
"""

import json
import logging
from pathlib import Path

from utils import count_tokens
from config import INPUT_TOKEN_PRICE_PER_MILLION, OUTPUT_TOKEN_PRICE_PER_MILLION

# Inițializăm logger-ul pentru acest modul
logger = logging.getLogger(__name__)


class ConversationContext:
    def __init__(self):
        self.messages = [self.assemble_system_prompt()]
        self.input_tokens = 0
        self.output_tokens = 0

    def assemble_system_prompt(self):
        prompts_dir = Path("knowledge/prompts")
        facts_registry_path = Path("knowledge/facts/registry.json")
        procedure_registry_path = Path("knowledge/procedures/registry.json")

        try:
            with open(facts_registry_path, encoding="utf-8") as f:
                facts_registry = json.load(f)
        except Exception as e:
            logger.error(f"Eroare la citirea facts_registry: {e}")
            facts_registry = []

        try:
            with open(procedure_registry_path, encoding="utf-8") as f:
                procedure_registry = json.load(f)
        except Exception as e:
            logger.error(f"Eroare la citirea procedure_registry: {e}")
            procedure_registry = []

        sections = []

        if prompts_dir.exists():
            for file in sorted(prompts_dir.glob("*.md")):
                try:
                    content = file.read_text(encoding="utf-8").strip()
                    sections.append(f"# {file.name} \n\n{content}")
                except Exception as e:
                    logger.error(
                        f"Eroare la citirea fișierului de prompt '{file.name}': {e}"
                    )

        for file in facts_registry:
            if file.get("always_load"):
                md_file = Path("knowledge/facts") / f"{file.get('id')}.md"
                if md_file.exists():
                    try:
                        sections.append(md_file.read_text(encoding="utf-8").strip())
                    except Exception as e:
                        logger.error(f"Eroare la citirea fact-ului '{md_file}': {e}")

        for file in procedure_registry:
            if file.get("always_load"):
                md_file = Path("knowledge/procedures") / f"{file.get('id')}.md"
                if md_file.exists():
                    try:
                        sections.append(md_file.read_text(encoding="utf-8").strip())
                    except Exception as e:
                        logger.error(f"Eroare la citirea procedurii '{md_file}': {e}")

        return {"role": "system", "content": "\n\n".join(sections)}

    def add_message(self, message):
        self.messages.append(message)
        self.input_tokens += count_tokens(message.get("content"))

    def get_history(self):
        return self.messages

    def track_output_tokens(self, message):
        self.output_tokens += count_tokens(message)

    def show_current_context_tokens(self):
        total_tokens = self.input_tokens + self.output_tokens
        total_cost_tokeni = (
            self.input_tokens * INPUT_TOKEN_PRICE_PER_MILLION / 1_000_000
            + self.output_tokens * OUTPUT_TOKEN_PRICE_PER_MILLION / 1_000_000
        )
        logger.info(
            f"Token Usage - Input: {self.input_tokens} | Output: {self.output_tokens} | Total: {total_tokens} | Cost: ${total_cost_tokeni:.6f}"
        )
        return total_cost_tokeni

    def recalculate_tokens(self):
        self.input_tokens = 0
        self.output_tokens = 0
        for msg in self.messages:
            try:
                nr_tokens = count_tokens(msg.get("content"))
                if msg["role"] in ["user", "system"]:
                    self.input_tokens += nr_tokens
                else:
                    self.output_tokens += nr_tokens
            except Exception as e:
                logger.error(f"Eroare la recalcularea tokenilor pentru mesajul din istoric: {e}")

    def compress_context(self, llm_client, keep_last_n_turns=3):
        messages_to_keep = keep_last_n_turns * 2

        if len(self.messages) <= 1 + messages_to_keep:
            return

        try:
            logger.info("Începe procesul de comprimare a istoricului de conversație...")
            system_prompt = self.messages[0]
            recent_messages = self.messages[-messages_to_keep:]
            messages_to_summarize = self.messages[1:-messages_to_keep]

            conversation_text = ""
            for message in messages_to_summarize:
                role_label = (
                    "Utilizator" if message.get("role") == "user" else "Asistent"
                )
                conversation_text += f"{role_label}: {message.get('content')}\n\n"

            summary_prompt = [
                {
                    "role": "system",
                    "content": "Esti un asistent specializat în comprimarea contextului. Răspunde DOAR cu un rezumat concis, sub formă de puncte cheie (bullet points), al informațiilor esențiale, deciziilor și datelor importante din conversație.",
                },
                {
                    "role": "user",
                    "content": f"Te rog să rezumi următoarea conversație în puncte cheie pentru a păstra contextul necesar unei discuții continue:\n\n{conversation_text}",
                },
            ]

            response = llm_client.generate_response(summary_prompt)
            context_summary = response["message"]["content"]

            summary_message = {
                "role": "system",
                "content": f"--- CONVERSATION SUMMARY SO FAR --- \n{context_summary}",
            }

            self.messages = [system_prompt, summary_message] + recent_messages
            self.recalculate_tokens()
            logger.info("Contextul a fost comprimat cu succes!")
        except Exception as e:
            logger.error(f"Eroare la comprimarea contextului: {e}")