import pytest
from embeddings_client import EmbeddingsClient

@pytest.fixture
def client():
    """Cream instanta noua de EmbeddingsClient pentru fiecare test."""
    return EmbeddingsClient()

def test_cosine_similarity_identici(client):
    vec1 = [1.0, 2.0, 3.0]
    vec2 = [1.0, 2.0, 3.0]

    assert client.cosine_similarity(vec1, vec2) == pytest.approx(1.0)

def test_cosine_similarity_diferiti(client):
    vec1_opus = [1.0, 0.0]
    vec2_opus = [-1.0, 0.0]
    assert client.cosine_similarity(vec1_opus,vec2_opus) == pytest.approx(-1.0)

    vec_a = [1.0, 2.0]
    vec_b = [2.0, 3.0]
    rezultat = client.cosine_similarity(vec_a, vec_b)
    assert 0.0 < rezultat < 1.0

def test_cosine_similarity_ortogonali(client):
    vec1 = [1.0, 0.0]
    vec2 = [0.0, 1.0]
    assert client.cosine_similarity(vec1, vec2) == pytest.approx(0.0)

def test_cosine_similarity_zero_magnitude(client):
    vec_normal = [1.0, 2.0, 3.0]
    vec_zero = [0.0, 0.0, 0.0]

    assert client.cosine_similarity(vec_zero, vec_normal) == 0.0
    
    assert client.cosine_similarity(vec_normal, vec_zero) == 0.0
    
    assert client.cosine_similarity(vec_zero, vec_zero) == 0.0