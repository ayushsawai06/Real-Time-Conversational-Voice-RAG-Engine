from voice_rag.services.rag import VectorStore


def test_vector_store_chunks_and_searches() -> None:
    store = VectorStore()
    text = "Python supports voice processing. Docker packages the application. AWS deploys the service."
    assert store.add_text(text, {"title": "Architecture"}) == 1
    matches = store.search("Docker container")
    assert matches
    assert matches[0][0].metadata["title"] == "Architecture"
