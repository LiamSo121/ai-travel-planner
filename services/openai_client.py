import os
from openai import OpenAI
import json

class OpenAIClient:
    def __init__(self):
        self.client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))

    def normalize_location(self, location_name):
        """
        Translates/Normalizes a location name to a standard English city or airport name.
        Example: "רומא" -> "Rome", "פריז" -> "Paris"
        """
        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You are a location normalizer. Output ONLY the standard English name of the city or airport. No extra text."},
                    {"role": "user", "content": f"Normalize this location to English: {location_name}"}
                ],
                max_tokens=20
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            print(f"OpenAI Normalization Error: {e}")
            return location_name

    def generate_itinerary(self, destination, start_date, end_date, interests, flight_response, hotel_data):
        """
        Generates a travel itinerary using OpenAI.
        """
        
        # Simplify Flight Data (SerpApi format)
        simplified_flights = []
        if flight_response:
            try:
                # flight_response is now a list of dicts from SerpApiClient
                for f in flight_response:
                    airline = f.get('airline', 'Unknown')
                    dept = f.get('departure', 'N/A')
                    arr = f.get('arrival', 'N/A')
                    price = f.get('price', 'N/A')
                    duration = f.get('duration', 'N/A')
                    link = f.get('link', '#')
                    
                    simplified_flights.append(f"{airline} | {dept} - {arr} | {duration}m | Price: {price} | Link: {link}")
            except Exception as e:
                print(f"Error parsing flights: {e}")
                
        # Simplify Hotel Data (Amadeus format)
        simplified_hotels = []
        if hotel_data:
            for h in hotel_data:
                try:
                    name = h.get('name', 'Unknown Hotel')
                    hotel_id = h.get('hotelId', '')
                    simplified_hotels.append(f"Hotel: {name} (ID: {hotel_id})")
                except:
                    continue

        # Construct the prompt
        prompt = f"""
        Create a trip plan for {destination} from {start_date} to {end_date}.
        Interests: {interests}
        
        REAL FLIGHT DATA FOUND:
        {json.dumps(simplified_flights, indent=2) if simplified_flights else "None found. Please generate 5 REALISTIC flight options."}
        
        REAL HOTEL DATA FOUND:
        {json.dumps(simplified_hotels, indent=2) if simplified_hotels else "None found. Please generate 5 REALISTIC hotel options."}
        
        INSTRUCTIONS:
        1. Select or generate exactly 5 Flight options. 
           - Include Airline Name, Outbound details, Return details (if round trip), Price.
           - Use the provided 'Link' if available, otherwise generate a Google Flights link.
        2. Select or generate exactly 5 Hotel options. Include Rating, Features, Price.
        3. Create a detailed Daily Plan.
        4. **IMPORTANT: WRITE EVERYTHING IN HEBREW.**
        
        Output MUST be valid JSON matching the specified structure.
        """

        system_prompt = """
        You are a Hebrew-speaking travel assistant. Output valid JSON only. 
        Structure:
        {
          "summary": "...",
          "flights": [ 
            {
                "airline": "...", 
                "flight_number": "...", 
                "departure_datetime": "...", 
                "arrival_datetime": "...", 
                "return_departure_datetime": "...", 
                "return_arrival_datetime": "...", 
                "duration": "...", 
                "stops": "...", 
                "price": "...", 
                "trip_type": "...", 
                "notes": "...",
                "booking_link": "https://..."
            } 
          ],
          "hotels": [ 
            {"name": "...", "area": "...", "rating": "...", "features": "...", "estimated_price_range": "...", "why_chosen": "..."} 
          ],
          "daily_plan": [ ... ],
          "extra_tips": [...],
          "email_subject": "...",
          "email_body_text": "...",
          "email_body_html": "..."
        }
        """

        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt}
                ],
                response_format={"type": "json_object"}
            )
            return json.loads(response.choices[0].message.content)
        except Exception as e:
            print(f"OpenAI Error: {e}")
            return None
