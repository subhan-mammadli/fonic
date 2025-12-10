import pytest
from src.ai import generate

def test_generate(mocker):
    mock_client = mocker.MagicMock()
    mock_client.chat.completions.create.return_value = mocker.MagicMock(
        choices = [mocker.MagicMock(message=mocker.MagicMock(content="FAKE OUTPUT"))]
    )

    mocker.patch("src.ai.openai.OpenAI", return_value=mock_client)

    result = generate("fake_api_key", "system prompt", "print('hello')")

    assert result == "FAKE OUTPUT"
    mock_client.chat.completions.create.assert_called_once()