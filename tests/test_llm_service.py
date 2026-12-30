from app.services.llm_service import LLMService


def test_llm_response():
    llm_service = LLMService()

    response = llm_service.generate_response(
        "Explain what Python is in two short sentences."
    )

    assert isinstance(response, str)
    assert len(response) > 0

    print("\nModel response:", response)
