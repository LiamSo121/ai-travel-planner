import os
from openai import OpenAI

class LocationService:
    def __init__(self):
        self.client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))

    def get_location_details(self, user_input):
        """
        Resolves a location name (Hebrew/English) to a standard English city name and IATA code using OpenAI.
        Returns a dictionary: {"city": "Budapest", "iata": "BUD"}
        """
        if not user_input:
            return None
            
        try:
            print(f"DEBUG: LocationService calling OpenAI for: '{user_input}'")
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You are a travel assistant. Output valid JSON ONLY. Format: {\"city\": \"Standard English City Name\", \"iata\": \"3-letter IATA Airport Code\"}. Example: {\"city\": \"Rome\", \"iata\": \"FCO\"}."},
                    {"role": "user", "content": f"Resolve this location: {user_input}"}
                ],
                max_tokens=50,
                response_format={"type": "json_object"}
            )
            result_text = response.choices[0].message.content.strip()
            print(f"DEBUG: LocationService OpenAI Result: '{result_text}'")
            
            import json
            return json.loads(result_text)
        except Exception as e:
            print(f"LocationService Error: {e}")
            return {"city": user_input, "iata": None}

    def validate_iata_code(self, code):
        """
        Checks if a code looks like a valid 3-letter IATA code.
        """
        return code and len(code) == 3 and code.isalpha()
