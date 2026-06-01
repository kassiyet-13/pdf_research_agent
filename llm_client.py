from openai import OpenAI


def build_image_content(pages: list[dict], detail: str = "low") -> list[dict]:
    """Build the image content blocks for the OpenAI message."""
    content = []
    for p in pages:
        content.append({
            "type": "text",
            "text": f"--- Page {p['page']} ---",
        })
        content.append({
            "type": "image_url",
            "image_url": {
                "url": f"data:image/png;base64,{p['base64']}",
                "detail": detail,
            },
        })
    return content


def ask_about_pdf(
    api_key: str,
    pages: list[dict],
    chat_history: list[dict],
    user_question: str,
    model: str = "gpt-4o",
    image_detail: str = "low",
) -> str:
    """
    Send the PDF pages (as images) together with the conversation history
    and the new user question to GPT-4o. Returns the assistant reply.

    chat_history is a list of {"role": "user"|"assistant", "content": str}.
    The PDF images are injected into the very first user message so the model
    always has visual context without re-sending images on every turn.
    """
    client = OpenAI(api_key=api_key)

    system_message = {
        "role": "system",
        "content": (
            "You are a helpful document analyst. "
            "The user has uploaded a PDF document. "
            "Answer questions about its content accurately and concisely. "
            "When referencing specific information, mention the page number. "
            "If the answer is not in the document, say so clearly."
        ),
    }

    messages = [system_message]

    if not chat_history:
        # First question — attach all PDF pages as images
        image_content = build_image_content(pages, detail=image_detail)
        first_user_message = {
            "role": "user",
            "content": image_content + [{"type": "text", "text": user_question}],
        }
        messages.append(first_user_message)
    else:
        # Subsequent questions — re-attach images only in the first user turn
        # to preserve context without inflating every message with images
        first_turn_rebuilt = False
        for entry in chat_history:
            if entry["role"] == "user" and not first_turn_rebuilt:
                image_content = build_image_content(pages, detail=image_detail)
                messages.append({
                    "role": "user",
                    "content": image_content + [{"type": "text", "text": entry["content"]}],
                })
                first_turn_rebuilt = True
            else:
                messages.append({"role": entry["role"], "content": entry["content"]})

        messages.append({"role": "user", "content": user_question})

    response = client.chat.completions.create(
        model=model,
        messages=messages,
        max_tokens=2048,
    )

    return response.choices[0].message.content
