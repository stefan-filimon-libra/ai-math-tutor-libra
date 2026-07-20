from unittest.mock import patch
import pytest
from conversation_context import ConversationContext

@pytest.fixture
def context_izolat():
    with patch.object(
        ConversationContext, 
        "assemble_system_prompt", 
        return_value={"role": "system", "content": "System prompt simulat"}
    ):
        return ConversationContext()


def test_initializare_context(context_izolat):
    assert len(context_izolat.messages) == 1
    assert context_izolat.messages[0]["role"] == "system"
    assert context_izolat.input_tokens == 0
    assert context_izolat.output_tokens == 0


def test_add_message_si_numarare_tokeni(context_izolat):
    # Simulăm că funcția count_tokens returnează fix 15 tokeni pentru orice text
    with patch("conversation_context.count_tokens", return_value=15):
        context_izolat.add_message({"role": "user", "content": "Salut, asistent!"})
    
    assert len(context_izolat.messages) == 2
    assert context_izolat.messages[1]["role"] == "user"
    assert context_izolat.input_tokens == 15


def test_recalculate_tokens_separat_pe_roluri(context_izolat):
    context_izolat.messages = [
        {"role": "system", "content": "System"},
        {"role": "user", "content": "Intrebare"},
        {"role": "assistant", "content": "Raspuns"}
    ]
    
    with patch("conversation_context.count_tokens", return_value=10):
        context_izolat.recalculate_tokens()
    
    assert context_izolat.input_tokens == 20
    assert context_izolat.output_tokens == 10