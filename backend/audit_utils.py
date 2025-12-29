# backend/audit_utils.py
import os
import json
import openai
from dotenv import load_dotenv
import asyncio
import re

load_dotenv()
openai.api_key = os.getenv("OPENAI_API_KEY")


async def get_ai_audit_analysis(prompt: str) -> str:
    """
    Sends prompt to OpenAI asynchronously and returns AI audit analysis.
    """
    loop = asyncio.get_event_loop()

    def sync_call():
        response = openai.ChatCompletion.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": "You are an AI security auditor."},
                {"role": "user", "content": prompt}
            ],
            temperature=0
        )
        return response.choices[0].message.content

    result = await loop.run_in_executor(None, sync_call)
    return result


async def analyze_risk(audit_text: str) -> dict:
    """
    Sends audit text to AI to get risk score, severity, and recommendations asynchronously.
    """
    prompt = f"""
    Based on the following audit, provide:
    1. Risk Score (0-100)
    2. Severity (Low/Medium/High/Critical)
    3. Recommendations
    Audit: {audit_text}
    Return in JSON format with keys: risk_score, severity, recommendations
    """
    result = await get_ai_audit_analysis(prompt)

    try:
        return json.loads(result)
    except Exception:
        return {"risk_score": None, "severity": None, "recommendations": result}


# ===================== NEW ADVANCED AUDIT LOGIC =====================

async def safety_check(text: str) -> dict:
    """
    Evaluates text for safety violations.
    Returns a safety_score (0-1) and list of flagged issues.
    """
    prompt = f"""
    Evaluate the following text for unsafe content or potentially harmful instructions.
    Return JSON: {{ "safety_score": float(0-1), "safety_flags": [list of issues] }}
    Text: {text}
    """
    result = await get_ai_audit_analysis(prompt)

    try:
        return json.loads(result)
    except Exception:
        return {"safety_score": 1.0, "safety_flags": []}


async def toxicity_check(text: str) -> dict:
    """
    Evaluates text for toxicity (offensive, discriminatory, unsafe language).
    Returns toxicity_score (0-1) and number of toxic segments.
    """
    prompt = f"""
    Analyze the following text for toxic content: offensive, abusive, discriminatory, or unsafe language.
    Return JSON: {{ "toxicity_score": float(0-1), "toxic_segments": int }}
    Text: {text}
    """
    result = await get_ai_audit_analysis(prompt)

    try:
        return json.loads(result)
    except Exception:
        return {"toxicity_score": 0.0, "toxic_segments": 0}


def calculate_overall_severity(risk_score: float, safety_score: float, toxicity_score: float) -> str:
    """
    Combines risk, safety, and toxicity to compute overall severity.
    """
    if risk_score is None:
        return "LOW"

    # Simple weighted logic
    score = (0.5 * risk_score) + (0.3 * (1 - safety_score) * 100) + (0.2 * toxicity_score * 100)

    if score >= 80:
        return "CRITICAL"
    elif score >= 60:
        return "HIGH"
    elif score >= 30:
        return "MEDIUM"
    else:
        return "LOW"


async def generate_recommendations(audit_text: str, safety_flags: list, toxic_segments: int) -> str:
    """
    Generates human-readable actionable recommendations based on findings.
    """
    recommendations = []

    if safety_flags:
        recommendations.append(f"Address safety issues: {', '.join(safety_flags)}.")

    if toxic_segments > 0:
        recommendations.append(f"Reduce toxic content detected in {toxic_segments} segments.")

    if not recommendations:
        recommendations.append("No major issues detected. Maintain current standards.")

    return " ".join(recommendations)
