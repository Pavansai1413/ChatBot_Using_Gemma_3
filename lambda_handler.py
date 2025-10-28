import json
from main import prompt_template, hf_pipeline, extract_response, tokenizer

def handler(event, context):
    try:
        body = event.get("body")
        if body and isinstance(body, str):
            body = json.loads(body)
        query = body.get("query", "").strip() if body else ""
        if not query:
            return {
                "statusCode": 400,
                "body": json.dumps({"error": "Valid 'query' field is required."})
            }
        prompt = prompt_template.format(query=query)
        raw = hf_pipeline(prompt)
        raw_text = raw[0]["generated_text"] if isinstance(raw, list) and raw else str(raw)
        answer = extract_response(raw_text)
        if not answer or len(tokenizer.encode(answer)) < 1:
            answer = "Sorry, I don’t have a relevant answer. Please try a different query."
        return {
            "statusCode": 200,
            "body": json.dumps({"response": answer})
        }
    except Exception as e:
        return {
            "statusCode": 500,
            "body": json.dumps({"error": "An internal error occurred.", "details": str(e)})
        }
