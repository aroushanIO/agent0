import json
import os
from urllib.request import Request, urlopen
from a0 import pack

def generate(provider, prompt):
    if provider == "OpenAI":
        model = os.environ["A0_OPENAI_MODEL"]
        url = "https://api.openai.com/v1/chat/completions"
        headers = {"Authorization": "Bearer " + os.environ["OPENAI_API_KEY"]}
        body = {"model":model,"messages":[{"role":"user","content":prompt}],
                "response_format":{"type":"json_object"},"max_completion_tokens":512}
    else:
        model = os.environ["A0_GEMINI_MODEL"]
        if not model.isascii() or not model.replace(".","").replace("-","").replace("_","").isalnum():
            raise ValueError("Invalid Gemini model ID")
        url = "https://generativelanguage.googleapis.com/v1beta/models/"+model+":generateContent"
        headers = {"x-goog-api-key":os.environ["GEMINI_API_KEY"]}
        body = {"contents":[{"parts":[{"text":prompt}]}],
                "generationConfig":{"responseMimeType":"application/json","maxOutputTokens":1024}}
    with urlopen(Request(url,pack(body).encode(),{"Content-Type":"application/json",**headers}),timeout=45) as response:
        data=json.loads(response.read(1_048_576))
    if provider == "OpenAI":
        return data["choices"][0]["message"]["content"],data.get("usage")
    parts=data["candidates"][0]["content"]["parts"]
    return "".join(p.get("text","") for p in parts if not p.get("thought")),data.get("usageMetadata")

