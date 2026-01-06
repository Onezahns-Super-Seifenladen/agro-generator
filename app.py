#!/usr/bin/env python3
"""
Flask app: UI + path-based generation using OpenAI (temperature=0).
"""

import hashlib
import os
import time
from typing import Optional

import openai
from flask import Flask, Response, redirect, render_template, request, url_for

from cache import get_cached_response, set_cached_response

# Configure OpenAI key and model via environment variables
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if not OPENAI_API_KEY:
    raise RuntimeError("Please set the OPENAI_API_KEY environment variable.")
openai.api_key = OPENAI_API_KEY

OPENAI_MODEL = "gpt-5-mini"
OPENAI_TEMPERATURE = 0.0

app = Flask(__name__, template_folder="templates")


def make_cache_key(prompt: str, model: str) -> str:
    """Create a stable cache key for prompt+model."""
    key_src = f"{model}||{prompt}"
    return hashlib.sha256(key_src.encode("utf-8")).hexdigest()


def call_openai(prompt: str, model: str) -> str:
    """Call OpenAI ChatCompletion with temperature 0 and return text."""
    messages = [
        {
            "role": "system",
            "content": "Generiere einen Agro Text zur Nutzung auf einer Webseite (kein HTML) basierend hier rauf:"
        },
        {"role": "user", "content": prompt}
    ]
    resp = openai.ChatCompletion.create(
        model=model,
        messages=messages,
        temperature=OPENAI_TEMPERATURE,
        max_tokens=800,
    )
    choice = resp.choices[0]
    text = choice.message.get("content", "").strip()
    return text


@app.route("/", methods=["GET"])
@app.route("/<path:subpath>", methods=["GET"])
def generate_from_path(subpath: str = ""):
    """
    Generate content based on the URL path.
    Example: GET /articles/how-to -> prompt "Generate content for path: /articles/how-to"
    """
    # Build a prompt from the path; keep it simple and deterministic
    prompt = f"Path: /{subpath}"
    key = make_cache_key(prompt, OPENAI_MODEL)
    cached = get_cached_response(key)
    if cached is not None:
        result = cached
        source = "cache"
    else:
        result = call_openai(prompt, OPENAI_MODEL)
        set_cached_response(key, result)
        source = "fresh"
    # Return plain text for easy piping and automation
    body = f"Source: {source}\nPath: /{subpath}\n\n{result}"
    return Response(body, mimetype="text/plain; charset=utf-8")


if __name__ == "__main__":
    # Default run on port 5000
    port = int(os.getenv("PORT", "5000"))
    app.run(host="0.0.0.0", port=port, debug=False)
