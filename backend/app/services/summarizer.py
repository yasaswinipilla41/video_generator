import os
import json
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def generate_synopsis(transcript: str) -> dict:
    """
    Analyzes the transcript and generates a summary, key takeaways, and keywords.
    Returns a dictionary with keys: summary, key_takeaways, keywords.
    """
    prompt = f"""
    You are an expert AI assistant that summarizes video transcripts.
    Analyze the following transcript and provide:
    1. A concise, engaging summary (1-2 paragraphs).
    2. A list of 5-7 key takeaways (bullet points).
    3. A list of 5-10 relevant keywords/tags.

    Respond ONLY with a valid JSON object using the following structure:
    {{
        "summary": "...",
        "key_takeaways": ["...", "..."],
        "keywords": ["...", "..."]
    }}

    Transcript:
    {transcript}
    """

    try:
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": "You are a helpful assistant designed to output JSON."},
                {"role": "user", "content": prompt}
            ],
            response_format={"type": "json_object"}
        )
        result = json.loads(response.choices[0].message.content)
        return result
    except Exception as e:
        # Fallback to gpt-4o-mini
        try:
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You are a helpful assistant designed to output JSON."},
                    {"role": "user", "content": prompt}
                ],
                response_format={"type": "json_object"}
            )
            result = json.loads(response.choices[0].message.content)
            return result
        except Exception as e_fallback:
            raise Exception(f"Failed to generate synopsis: {str(e_fallback)}")
