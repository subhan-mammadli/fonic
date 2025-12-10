import openai

def generate(api_key: str, prompt: str, code: str):
    client = openai.OpenAI(
        base_url="https://models.github.ai/inference",
        api_key=api_key,
    )

    response = client.chat.completions.create(
        messages=[
            {
                "role": "system",
                "content": prompt,
            },
            {
                "role": "user",
                "content": code,
            }
        ],
        model="openai/gpt-4o",
        temperature=1,
        max_tokens=4096,
        top_p=1
    )

    return response.choices[0].message.content

