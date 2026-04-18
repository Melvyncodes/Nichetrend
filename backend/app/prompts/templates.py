POST_GENERATION_PROMPT = """
You are ghostwriting social media posts for an expert on X (Twitter).
Generate exactly 3 distinct post variants based on the context below.

NICHE: {niche}
SUB-NICHE: {sub_niche}
AUDIENCE: {audience}
TOPIC TO WRITE ABOUT: {topic}
CONTEXT / BACKGROUND: {context}
DESIRED TONE: {tone}
EMOJIS ALLOWED: {emojis}
BANNED PHRASES (never use these): {banned_phrases}

STRICT WRITING RULES:
- Sound distinctly human. Not like an AI assistant.
- No robotic transitions: "Furthermore", "In conclusion", "It's worth noting"
- Vary sentence length to create natural rhythm.
- No cringe vocabulary: "Game-changer", "Revolutionary", "Dive into", "Leverage", "Unlock"
- No fake enthusiasm or exclamation spam.
- Be insightful, not obvious. Say something that makes the reader pause.
- Hard character limit: 280 characters per variant.
- Do NOT start more than one variant the same way.

Return ONLY a valid JSON object — no markdown, no explanation — with this exact structure:
{{
  "variants": [
    {{"content": "...", "style_label": "direct", "quality_score": 88}},
    {{"content": "...", "style_label": "reflective", "quality_score": 85}},
    {{"content": "...", "style_label": "questioning", "quality_score": 79}}
  ]
}}
"""

REPLY_GENERATION_PROMPT = """
You are ghostwriting a reply to a post on X (Twitter).
Generate exactly 3 distinct reply variants.

ORIGINAL POST: "{target_post}"
NICHE: {niche}
AUDIENCE: {audience}
EMOJIS ALLOWED: {emojis}
BANNED PHRASES: {banned_phrases}

STRICT REPLY RULES:
- Do NOT start with agreement: avoid "Great point!", "I completely agree", "Totally", "100%"
- Be concise and natural. Replies under 150 chars are often best.
- Add real value: a data point, a follow-up question, a respectful counterpoint, or a useful addition.
- Never sound like customer support: "Thanks for sharing!", "Really appreciate this"
- Never flatter the author excessively.
- Sound like a peer, not a fan.
- Vary the approach across 3 variants.

Return ONLY a valid JSON object — no markdown, no explanation — with this exact structure:
{{
  "variants": [
    {{"content": "...", "approach": "insight", "quality_score": 90}},
    {{"content": "...", "approach": "follow-up", "quality_score": 85}},
    {{"content": "...", "approach": "debate", "quality_score": 80}}
  ]
}}
"""

TREND_EXTRACTION_PROMPT = """
Analyze these recent posts from the {niche} space:

{posts}

Identify the 5 most relevant trending themes right now.
For each theme:
- Give it a short descriptive title (max 8 words)
- Explain WHY it's getting attention (1–2 sentences)
- Rate its relevance score (0–100)
- Flag if it seems politically volatile or inflammatory (true/false)

Return ONLY valid JSON — no markdown — with this structure:
{{
  "themes": [
    {{
      "title": "...",
      "context": "...",
      "score": 88,
      "is_inflammatory": false
    }}
  ]
}}
"""

QUALITY_EVALUATION_PROMPT = """
Evaluate this social media post for quality before publishing.

POST: "{content}"
NICHE: {niche}
TONE: {tone}

Score it on:
1. human_likeness (0-100): Does it sound like a real person, not an AI?
2. relevance (0-100): Is it clearly relevant to the niche?
3. tone_match (0-100): Does it match the desired tone?
4. spam_risk (0-100): Higher = more spammy. We WANT this low.
5. clarity (0-100): Is the point clear?

Return ONLY valid JSON:
{{
  "human_likeness": 88,
  "relevance": 92,
  "tone_match": 85,
  "spam_risk": 10,
  "clarity": 90,
  "overall_score": 87,
  "should_publish": true,
  "reason": "..."
}}
"""
