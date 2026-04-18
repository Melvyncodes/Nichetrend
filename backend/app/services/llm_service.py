import json
import google.generativeai as genai
from app.core.config import settings
from app.prompts.templates import (
    POST_GENERATION_PROMPT,
    REPLY_GENERATION_PROMPT,
    TREND_EXTRACTION_PROMPT,
    QUALITY_EVALUATION_PROMPT,
)

genai.configure(api_key=settings.GEMINI_API_KEY)

model = genai.GenerativeModel(
    "gemini-1.5-flash",
    generation_config={"response_mime_type": "application/json"},
)


def _parse(text: str) -> dict:
    """Safely parse JSON from Gemini response."""
    clean = text.strip().strip("```json").strip("```").strip()
    return json.loads(clean)


async def generate_post_variants(profile, topic) -> list:
    prompt = POST_GENERATION_PROMPT.format(
        niche=profile.niche,
        sub_niche=profile.sub_niche or "",
        audience=profile.audience_description or "general audience",
        topic=topic.title_or_topic,
        context=topic.raw_context or "",
        tone=profile.tone,
        emojis="Yes" if profile.emojis_allowed else "No",
        banned_phrases=profile.banned_phrases or "none",
    )
    try:
        response = await model.generate_content_async(prompt)
        data = _parse(response.text)
        return data.get("variants", [])
    except Exception as e:
        print(f"[LLM] Post generation failed: {e}")
        return []


async def generate_reply_variants(profile, target_text: str) -> list:
    prompt = REPLY_GENERATION_PROMPT.format(
        target_post=target_text,
        niche=profile.niche,
        audience=profile.audience_description or "general audience",
        emojis="Yes" if profile.emojis_allowed else "No",
        banned_phrases=profile.banned_phrases or "none",
    )
    try:
        response = await model.generate_content_async(prompt)
        data = _parse(response.text)
        return data.get("variants", [])
    except Exception as e:
        print(f"[LLM] Reply generation failed: {e}")
        return []


async def extract_trends(niche: str, posts: list) -> list:
    posts_text = "\n".join([f"- {p}" for p in posts[:30]])
    prompt = TREND_EXTRACTION_PROMPT.format(niche=niche, posts=posts_text)
    try:
        response = await model.generate_content_async(prompt)
        data = _parse(response.text)
        return data.get("themes", [])
    except Exception as e:
        print(f"[LLM] Trend extraction failed: {e}")
        return []


async def evaluate_quality(content: str, niche: str, tone: str) -> dict:
    prompt = QUALITY_EVALUATION_PROMPT.format(
        content=content, niche=niche, tone=tone
    )
    try:
        response = await model.generate_content_async(prompt)
        return _parse(response.text)
    except Exception as e:
        print(f"[LLM] Quality evaluation failed: {e}")
        return {"overall_score": 0, "should_publish": False, "reason": str(e)}


def select_best_variant(variants: list, min_score: float = 75.0) -> dict | None:
    """Return the highest-scoring variant above the minimum threshold."""
    valid = [v for v in variants if v.get("quality_score", 0) >= min_score]
    if not valid:
        return None
    return sorted(valid, key=lambda x: x["quality_score"], reverse=True)[0]
