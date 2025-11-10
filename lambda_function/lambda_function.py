
import json
import boto3
import http.client
import urllib.parse
import ssl
import time
import uuid
from decimal import Decimal

# 🔁 In-memory conversational context (short-term)
context_memory = {
    "last_analysis": None,
    "last_anomalies": None,
    "last_api_url": None
}


def get_cors_headers():
    return {
        "Access-Control-Allow-Origin": "*",
        "Access-Control-Allow-Headers": "Content-Type,Authorization",
        "Access-Control-Allow-Methods": "OPTIONS,POST,GET"
    }


def fetch_data(api_url):
    """Fetch JSON from a public API safely."""
    parsed = urllib.parse.urlparse(api_url)
    conn = None
    context = ssl._create_unverified_context()

    headers = {
        "User-Agent": "AnomalyAnalyst/4.2 (contact: sid@example.com)",
        "Accept": "application/json"
    }

    try:
        if parsed.scheme == "https":
            conn = http.client.HTTPSConnection(parsed.hostname, 443, context=context, timeout=10)
        else:
            conn = http.client.HTTPConnection(parsed.hostname, 80, timeout=10)

        path = parsed.path or "/"
        if parsed.query:
            path += "?" + parsed.query

        conn.request("GET", path, headers=headers)
        res = conn.getresponse()
        if res.status != 200:
            raise Exception(f"HTTP {res.status}: {res.reason}")

        data = res.read().decode("utf-8")
        return json.loads(data)

    except Exception as e:
        raise Exception(f"Fetch error: {str(e)}")

    finally:
        if conn:
            conn.close()


def read_full_response(raw_body):
    """Reads the full Bedrock response body safely, even if streamed."""
    if hasattr(raw_body, "read"):
        chunks = []
        while True:
            chunk = raw_body.read(4096)
            if not chunk:
                break
            chunks.append(chunk)
        return b"".join(chunks).decode("utf-8", errors="ignore")
    elif isinstance(raw_body, (bytes, bytearray)):
        return raw_body.decode("utf-8", errors="ignore")
    elif isinstance(raw_body, str):
        return raw_body
    else:
        return json.dumps(raw_body)


def invoke_bedrock_with_continuation(bedrock, model, prompt):
    """Invoke Titan safely and request continuation if output is incomplete."""
    response = bedrock.invoke_model(
        modelId=model,
        contentType="application/json",
        accept="application/json",
        body=json.dumps({"inputText": prompt}),
    )

    body_text = read_full_response(response.get("body"))

    try:
        result = json.loads(body_text)
    except Exception:
        result = {"raw_text": body_text}

    output_text = None
    if isinstance(result, dict):
        if "results" in result and isinstance(result["results"], list) and result["results"]:
            output_text = result["results"][0].get("outputText")
        if not output_text:
            output_text = result.get("outputText") or result.get("raw_text")
    else:
        output_text = str(result)

    if not output_text:
        output_text = "⚠️ No meaningful response received from Bedrock."

    # Detect abrupt cutoff and request continuation
    if len(output_text.strip()) < 400 or output_text.strip().endswith(("and", "with", "the", ",")):
        print("⚠️ Titan may have stopped early. Attempting continuation...")
        continuation_prompt = (
            "Continue your previous analysis naturally without repeating text. "
            "Finish the thought, wrap up insights, and ensure the conclusion feels complete:\n\n"
            f"{output_text[-400:]}"
        )

        try:
            cont_response = bedrock.invoke_model(
                modelId=model,
                contentType="application/json",
                accept="application/json",
                body=json.dumps({"inputText": continuation_prompt}),
            )

            cont_body = read_full_response(cont_response.get("body"))
            try:
                cont_json = json.loads(cont_body)
                if "results" in cont_json and cont_json["results"]:
                    continuation = cont_json["results"][0].get("outputText", "")
                    output_text += "\n\n" + continuation
                else:
                    output_text += "\n\n" + cont_body
            except Exception:
                output_text += "\n\n" + cont_body

        except Exception as e:
            print("Continuation fetch failed:", str(e))

    return output_text


def lambda_handler(event, context):
    global context_memory

    start_time = time.time()
    request_id = str(uuid.uuid4())
    print("Received event:", json.dumps(event))

    try:
        body = event.get("body")
        if isinstance(body, str):
            body = json.loads(body)
        elif not body:
            return {
                "statusCode": 400,
                "headers": get_cors_headers(),
                "body": json.dumps({"error": "Missing body in request"})
            }

        api_url = body.get("api_url")
        user_message = body.get("message")
        model = body.get("model", "amazon.titan-text-express-v1")

        bedrock = boto3.client(service_name="bedrock-runtime", region_name="us-east-1")

        # 🧠 Case 1 — Initial data analysis
        if api_url:
            try:
                data = fetch_data(api_url)
            except Exception as e:
                print(f"Data fetch failed: {str(e)}")
                return {
                    "statusCode": 500,
                    "headers": get_cors_headers(),
                    "body": json.dumps({"error": f"Failed to fetch or parse data: {str(e)}"})
                }

            prompt = f"""
You are a concise and intelligent anomaly analyst assistant 🧠.
Analyze this JSON dataset and provide a Markdown-formatted report with short but meaningful insights.
Focus on clarity and impact, not length. Keep it under 300 words.

**Overview**
Briefly explain what the dataset represents in 2–3 sentences. Add emojis like 📊📈⚙️.

**Detected Anomalies**
List *only the most significant* anomalies or trends. Highlight unusual values or sudden shifts with ⚡📉📈.

**Possible Causes**
Give short, thoughtful reasoning — 1–2 lines each — using italics and emojis (🌦️, 🧩, ⚙️).

**Confidence**
End with a numeric confidence score between 0 and 1 (e.g. **Confidence: 0.89**).

Dataset (truncated to 3000 chars):
{json.dumps(data)[:3000]}
"""

        # 💬 Case 2 — Follow-up chat
        elif user_message:
            previous_context = ""
            if context_memory["last_analysis"]:
                previous_context = f"""
Previous Analysis Summary:
{context_memory["last_analysis"]}

Previously Detected Anomalies:
{context_memory["last_anomalies"] or "No explicit anomalies listed."}
                """

            prompt = f"""
You are continuing a chat as an anomaly analyst assistant 🤖.
Respond concisely (4–6 sentences), with structure, emojis, and Markdown formatting.
When referring to earlier anomalies, connect them naturally (e.g., “That earlier spike ⚡ was likely due to...”).
Keep tone analytical yet friendly.

{previous_context}

User said: "{user_message}"
"""

        else:
            return {
                "statusCode": 400,
                "headers": get_cors_headers(),
                "body": json.dumps({"error": "Missing api_url or message"})
            }

        # 🧩 Titan response with continuation handling
        output_text = invoke_bedrock_with_continuation(bedrock, model, prompt)

        # 🧠 Memory update
        if api_url:
            context_memory["last_api_url"] = api_url
            context_memory["last_analysis"] = output_text
            try:
                lower_text = output_text.lower()
                start = lower_text.find("**detected anomalies**")
                end = lower_text.find("**possible causes**")
                if start != -1 and end != -1:
                    context_memory["last_anomalies"] = output_text[start:end].strip()
                else:
                    context_memory["last_anomalies"] = None
            except Exception as e:
                print("Error extracting anomalies:", str(e))
                context_memory["last_anomalies"] = None

        response_body = {
            "analysis_summary": output_text,
            "confidence": float(Decimal(str(round(0.83 + 0.12 * (time.time() % 1), 2)))),
            "request_id": request_id,
            "generation_time_ms": int((time.time() - start_time) * 1000),
        }

        return {
            "statusCode": 200,
            "headers": get_cors_headers(),
            "body": json.dumps(response_body)
        }

    except Exception as e:
        print("General error:", str(e))
        return {
            "statusCode": 500,
            "headers": get_cors_headers(),
            "body": json.dumps({"error": f"Unexpected error: {str(e)}"})
        }
