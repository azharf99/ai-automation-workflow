import json
from typing import List, Optional
from groq import Groq
from google import genai
from google.genai import types
from core.domain.entities import VideoConcept, VideoScript
from core.ports.llm import LLMPort

class GroqLLMAdapter(LLMPort):
    def __init__(self, api_key: str, model_name: str = "llama-3.3-70b-versatile"):
        self.client = Groq(api_key=api_key)
        self.model_name = model_name

    def _call_llm_json(self, system_prompt: str, user_prompt: str) -> dict:
        chat_completion = self.client.chat.completions.create(
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            model=self.model_name,
            response_format={"type": "json_object"},
            temperature=0.7
        )
        response_content = chat_completion.choices[0].message.content
        return json.loads(response_content)

    def generate_concept(self, theme: str, target_audience: str, avatar_description: str) -> VideoConcept:
        system_prompt = (
            "You are an expert content creator for Algonova Indonesia, a school teaching programming and math to children 5-17. "
            "Your task is to generate a creative video concept based on a theme and target audience. "
            "You must output a JSON object matching this schema: "
            '{"theme": "...", "angle": "...", "visual_description": "...", "target_audience": "..."}'
        )
        
        user_prompt = (
            f"Theme: {theme}\n"
            f"Target Audience: {target_audience}\n"
            f"The video will feature an AI Avatar with this description: {avatar_description}\n"
            "Create a highly engaging hook/angle and visual theme."
        )

        data = self._call_llm_json(system_prompt, user_prompt)
        return VideoConcept(**data)

    def generate_concepts_bulk(self, theme: str, target_audience: str, avatar_description: str, count: int) -> List[VideoConcept]:
        system_prompt = (
            "You are an expert content creator for Algonova Indonesia, a school teaching programming and math to children 5-17. "
            "Your task is to generate multiple distinct and creative video concepts based on a general theme and target audience. "
            "You must output a JSON object containing a list of concepts matching this schema: "
            '{"concepts": [{"theme": "...", "angle": "...", "visual_description": "...", "target_audience": "..."}, ...]}'
        )
        
        user_prompt = (
            f"Generate exactly {count} distinct video concepts.\n"
            f"General Theme: {theme}\n"
            f"Target Audience: {target_audience}\n"
            f"Persistent AI Avatar details: {avatar_description}"
        )

        data = self._call_llm_json(system_prompt, user_prompt)
        return [VideoConcept(**c) for c in data.get("concepts", [])]

    def generate_script(self, concept: VideoConcept, avatar_description: str) -> VideoScript:
        system_prompt = (
            "You are an expert social media scriptwriter for Algonova Indonesia. "
            "You must write the exact Indonesian spoken script (voiceover) and a detailed English prompt for Higgsfield (video generator). "
            "The voiceover should be friendly, clear, under 30 seconds (around 60-80 words), and end with a call to action to join Algonova. "
            "The visual prompt for Higgsfield MUST describe the visual scene and include the persistent avatar description provided to keep it consistent. "
            "Output a JSON object matching this schema: "
            '{"voiceover_text": "...", "visual_prompt": "...", "caption_text": "..."}'
        )

        user_prompt = (
            f"Concept Theme: {concept.theme}\n"
            f"Concept Angle/Hook: {concept.angle}\n"
            f"Target Audience: {concept.target_audience}\n"
            f"Avatar Character Description to maintain: {avatar_description}\n"
            "Generate the Indonesian voiceover and the English text-to-video prompt."
        )

        data = self._call_llm_json(system_prompt, user_prompt)
        return VideoScript(concept=concept, **data)


class GeminiLLMAdapter(LLMPort):
    def __init__(self, api_key: str, model_name: str = "gemini-2.5-flash"):
        self.client = genai.Client(api_key=api_key)
        self.model_name = model_name

    def _call_llm_json(self, system_prompt: str, user_prompt: str) -> dict:
        response = self.client.models.generate_content(
            model=self.model_name,
            contents=user_prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                system_instruction=system_prompt
            )
        )
        return json.loads(response.text)

    def generate_concept(self, theme: str, target_audience: str, avatar_description: str) -> VideoConcept:
        system_prompt = (
            "You are an expert content creator for Algonova Indonesia, a school teaching programming and math to children 5-17. "
            "Generate a creative video concept in JSON format matching this schema: "
            '{"theme": "string", "angle": "string", "visual_description": "string", "target_audience": "string"}'
        )
        user_prompt = (
            f"Theme: {theme}\n"
            f"Target Audience: {target_audience}\n"
            f"Avatar Character Description: {avatar_description}"
        )
        data = self._call_llm_json(system_prompt, user_prompt)
        return VideoConcept(**data)

    def generate_concepts_bulk(self, theme: str, target_audience: str, avatar_description: str, count: int) -> List[VideoConcept]:
        system_prompt = (
            "You are an expert content creator for Algonova Indonesia, a school teaching programming and math to children 5-17. "
            "Generate multiple distinct and creative video concepts based on a general theme in JSON format matching this schema: "
            '{"concepts": [{"theme": "string", "angle": "string", "visual_description": "string", "target_audience": "string"}]}'
        )
        user_prompt = (
            f"Generate exactly {count} distinct video concepts.\n"
            f"General Theme: {theme}\n"
            f"Target Audience: {target_audience}\n"
            f"Avatar Character Description: {avatar_description}"
        )
        data = self._call_llm_json(system_prompt, user_prompt)
        return [VideoConcept(**c) for c in data.get("concepts", [])]

    def generate_script(self, concept: VideoConcept, avatar_description: str) -> VideoScript:
        system_prompt = (
            "You are an expert social media scriptwriter for Algonova Indonesia. "
            "Generate an Indonesian voiceover script (under 30 seconds) and an English Higgsfield text-to-video prompt "
            "maintaining the avatar consistency. "
            "Output JSON format matching this schema: "
            '{"voiceover_text": "string", "visual_prompt": "string", "caption_text": "string"}'
        )
        user_prompt = (
            f"Concept: {concept.model_dump_json()}\n"
            f"Avatar Character Description: {avatar_description}"
        )
        data = self._call_llm_json(system_prompt, user_prompt)
        return VideoScript(concept=concept, **data)
