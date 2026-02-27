import os
import logging
import google.generativeai as genai
from dotenv import load_dotenv
from datetime import datetime
from .rag_engine import RAGEngine

load_dotenv()

logger = logging.getLogger("thanatos.ai")

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
genai.configure(api_key=GEMINI_API_KEY)

model = genai.GenerativeModel("gemini-1.5-flash")

rag_engine = RAGEngine()


class AIProcessor:

    @staticmethod
    def calculate_base_risk(telemetry: dict):
        risk = 0
        flags = []

        if telemetry["cpu_usage"] > 85:
            risk += 20
            flags.append("High CPU usage anomaly")

        if telemetry["memory_usage"] > 90:
            risk += 20
            flags.append("Memory spike anomaly")

        if len(telemetry["running_processes"]) > 200:
            risk += 15
            flags.append("Process explosion anomaly")

        if telemetry["location"].lower() not in ["trusted-location", "india", "office"]:
            risk += 15
            flags.append("Unrecognized login location")

        login_hour = datetime.fromisoformat(str(telemetry["login_time"])).hour
        if login_hour < 5 or login_hour > 23:
            risk += 10
            flags.append("Abnormal login time")

        return min(risk, 70), flags

    @staticmethod
    async def analyze(telemetry: dict):
        base_risk, flags = AIProcessor.calculate_base_risk(telemetry)

        rag_context = rag_engine.query_threat_intel(str(telemetry))

        prompt = f"""
You are a Zero-Trust Cybersecurity AI.

Telemetry:
{telemetry}

Threat Intelligence Context:
{rag_context}

Base Risk Score: {base_risk}

Provide:
- Final risk score (0-100)
- Threat type
- Human readable explanation
- Recommended action
"""

        try:
            response = model.generate_content(prompt)
            explanation = response.text.strip()

            final_risk = min(base_risk + 20, 100)

            return {
                "risk_score": final_risk,
                "threat_type": "Behavioral Anomaly",
                "explanation": explanation,
                "recommended_action": "Initiate step-up authentication and isolate endpoint.",
                "zero_trust_flags": flags
            }

        except Exception as e:
            logger.error(f"Gemini analysis failed: {e}")

            return {
                "risk_score": base_risk,
                "threat_type": "Analysis Error",
                "explanation": "AI analysis failed. Defaulting to heuristic risk model.",
                "recommended_action": "Manual review required.",
                "zero_trust_flags": flags
            }