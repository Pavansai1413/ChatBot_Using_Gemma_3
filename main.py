from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from langchain_huggingface import HuggingFacePipeline  
from transformers import AutoModelForCausalLM, AutoTokenizer, pipeline
import torch
from dotenv import load_dotenv
import os
import re
import json

load_dotenv()

app = Flask(__name__)
CORS(app)

# Load model and tokenizer
model_path = "./models--google--gemma-3-270m-it"
try:
    tokenizer = AutoTokenizer.from_pretrained(model_path, use_fast=True)
    model = AutoModelForCausalLM.from_pretrained(model_path)
except Exception as e:
    app.logger.error(f"Failed to load model from '{model_path}': {e}")
    raise

# Direct prompt template as a string
prompt_template = (
    "You are a helpful assistant. Answer the following question concisely, precisely and with perfect ending in English using only facts you know and avoid repeating answers. \n{query}\nAnswer:"
)

# Improved pipeline config for better answer quality
hf_pipeline = pipeline(
    "text-generation",
    model=model,
    tokenizer=tokenizer,
    max_new_tokens=200,
    do_sample=True,
    temperature=0.4,
    top_p=0.70,
    top_k=100,
    repetition_penalty=1.2,
    pad_token_id=tokenizer.pad_token_id,
    eos_token_id=tokenizer.eos_token_id
)
llm = HuggingFacePipeline(pipeline=hf_pipeline)

def extract_response(text: str, prompt: str) -> str:
    if text.startswith(prompt):
        text = text[len(prompt):].strip()
    if "Answer:" in text:
        return text.split("Answer:", 1)[-1].strip()
    return text.strip()

@app.route("/query", methods=["POST"])
def query_endpoint():
    try:
        data = request.get_json(silent=True)
        if not data or "query" not in data or not str(data["query"]).strip():
            app.logger.error("Invalid or empty query")
            return jsonify({"error": "Valid 'query' field is required."}), 400

        query = str(data["query"]).strip()[:200]
        prompt = prompt_template.format(query=query)

        raw = llm.invoke(prompt)
        raw_text = raw.get("generated_text", str(raw)) if isinstance(raw, dict) else str(raw)
        answer = extract_response(raw_text, prompt)

        if not answer or len(tokenizer.encode(answer)) < 1:
            answer = "Sorry, I don’t have a relevant answer. Please try a different query."
        return jsonify({"response": answer}), 200

    except Exception as e:
        app.logger.exception("Error in /query")
        return jsonify({"error": "An internal error occurred."}), 500

@app.route("/")
def home():
    return render_template("index.html")

if __name__ == "__main__":
    port = int(os.getenv("PORT", "8000"))
    app.run(host="0.0.0.0", port=port)