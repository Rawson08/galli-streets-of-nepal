"""Voice catalogue for the GTA Nepal voice bank (Indic Parler-TTS speaker names + description prompts).

Each voice: speaker name (from the model card's speaker table), gender, base style words, and an optional
offline post-process (pitch shift in semitones, speed) applied after synthesis to widen variety
(elders slower/lower, kids pitched up).  Emotion words are appended per line.
"""

QUALITY = "The recording is of very high quality, with the speaker's voice sounding clear and very close up."

VOICES = {
    # ---- Nepali-capable (Devanagari) male
    "m_rohit":   {"g": "m", "who": "Rohit", "style": "a moderate pace and a natural, conversational tone"},
    "m_aman":    {"g": "m", "who": "Aman", "style": "a slightly fast pace and a lively tone"},
    "m_karan":   {"g": "m", "who": "Karan", "style": "a moderate pace and a slightly low pitch"},
    "m_bikram":  {"g": "m", "who": "Bikram", "style": "a fast pace and a high pitch"},
    "m_sanjay":  {"g": "m", "who": "Sanjay", "style": "a moderate pace and a firm tone"},
    "m_nikhil":  {"g": "m", "who": "Nikhil", "style": "a slightly fast pace"},
    "m_prakash": {"g": "m", "who": "Prakash", "style": "a moderate pace"},
    "m_terai":   {"g": "m", "who": "Bhanu", "style": "a relaxed pace and a warm tone"},
    "m_elder":   {"g": "m", "who": "Karan", "style": "a slow pace, a low pitch and a slightly hoarse, aged voice", "pp": {"semi": -1.5, "speed": 0.92}},
    # ---- female
    "f_amrita":  {"g": "f", "who": "Amrita", "style": "a moderate pace and a natural, conversational tone"},
    "f_divya":   {"g": "f", "who": "Divya", "style": "a moderate pace"},
    "f_rani":    {"g": "f", "who": "Rani", "style": "a slightly fast pace"},
    "f_maya":    {"g": "f", "who": "Maya", "style": "a moderate pace and a bright tone"},
    "f_sunita":  {"g": "f", "who": "Sunita", "style": "a moderate pace"},
    "f_terai":   {"g": "f", "who": "Champa", "style": "a relaxed pace and a warm tone"},
    "f_elder":   {"g": "f", "who": "Rani", "style": "a slow pace, a low pitch and a shaky, aged voice", "pp": {"semi": -1.0, "speed": 0.9}},
    "kid":       {"g": "f", "who": "Maya", "style": "a fast pace and a very high pitch, sounding young", "pp": {"semi": 4.0, "speed": 1.0}},
    # ---- fixed characters
    "bishnu":    {"g": "m", "who": "Karan", "style": "a slightly slow, confident, gravelly delivery with a low pitch", "pp": {"semi": -2.0, "speed": 1.0}},
    "player":    {"g": "m", "who": "Rohit", "style": "a slightly fast pace and a cheeky, confident tone"},
    # ---- English (tourists): style transfer by accent description
    "en_m_tourist": {"g": "m", "who": "A male speaker with an American accent", "style": "a moderate pace", "lang": "en"},
    "en_f_tourist": {"g": "f", "who": "A female speaker with a British accent", "style": "a moderate pace", "lang": "en"},
    "en_m_tourist2": {"g": "m", "who": "A male speaker with an Australian accent", "style": "a slightly fast pace", "lang": "en"},
    "en_f_tourist2": {"g": "f", "who": "A female speaker with a German accent", "style": "a moderate pace", "lang": "en"},
}

EMO = {
    "calm": "speaks in a calm, friendly, conversational tone",
    "happy": "speaks in a happy, animated and expressive tone",
    "angry": "speaks loudly in an angry, outraged and very expressive tone",
    "shout": "shouts loudly and urgently, calling out to a crowd, very expressive",
    "command": "speaks in a loud, commanding, stern tone",
    "fear": "speaks in a frightened, panicked and breathless tone",
    "sad": "speaks in a sad, tired tone",
    "radio": "speaks in a flat, monotone news-like delivery",
    "surprise": "speaks in a surprised, excited tone",
}


def describe(voice_id: str, emo: str = "calm") -> str:
    v = VOICES[voice_id]
    who = v["who"]
    e = EMO.get(emo, EMO["calm"])
    if who.startswith("A "):
        return f"{who} {e}, with {v['style']}. {QUALITY}"
    return f"{who} {e}, with {v['style']}. {QUALITY}"
