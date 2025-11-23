import os
from serpapi import GoogleSearch

class SerpApiClient:
    def __init__(self):
        self.api_key = os.getenv('SERPAPI_API_KEY')
        if not self.api_key:
            print("WARNING: SERPAPI_API_KEY not found in environment variables.")

    def search_flights(self, origin, destination, departure_date, return_date=None, currency='ILS'):
        """
        Search for flights using SerpApi (Google Flights engine).
        Returns a list of flight options.
        """
        if not self.api_key:
            return []

        params = {
            "engine": "google_flights",
            "departure_id": origin,
            "arrival_id": destination,
            "outbound_date": departure_date,
            "currency": currency,
            "hl": "en", # Language
            "api_key": self.api_key
        }

        if return_date:
            params["return_date"] = return_date
            params["type"] = "1" # Round trip
        else:
            params["type"] = "2" # One way

        try:
            print(f"DEBUG: SerpApi Search Params: {params}")
            search = GoogleSearch(params)
            results = search.get_dict()
            
            # --- FULL DEBUG LOGGING ---
            import json
            print(f"DEBUG: Full SerpApi Response Keys: {list(results.keys())}")
            if 'error' in results:
                print(f"DEBUG: SerpApi Error Message: {results['error']}")
            # print(f"DEBUG: Raw SerpApi Result: {json.dumps(results, indent=2)}") # Uncomment for massive log
            # --------------------------
            
            # Extract best flights
            best_flights = results.get('best_flights', [])
            other_flights = results.get('other_flights', [])
            all_flights = best_flights + other_flights
            
            simplified_results = []
            
            for flight in all_flights[:10]: # Top 10
                flight_data = {}
                
                # Price
                flight_data['price'] = flight.get('price', 0)
                
                # Legs (Outbound / Return)
                flights_list = flight.get('flights', [])
                if not flights_list:
                    continue
                    
                first_leg = flights_list[0]
                flight_data['airline'] = first_leg.get('airline', 'Unknown')
                flight_data['flight_number'] = first_leg.get('flight_number', '')
                flight_data['departure'] = first_leg.get('departure_airport', {}).get('time', '')
                flight_data['arrival'] = first_leg.get('arrival_airport', {}).get('time', '')
                flight_data['duration'] = flight.get('total_duration', 0)
                
                # Booking Link (Google Flights usually provides a token or link, SerpApi might give deep links)
                # For now, we'll construct a generic Google Flights link if specific one isn't there
                flight_data['link'] = "https://www.google.com/travel/flights" 
                
                simplified_results.append(flight_data)
                
            return simplified_results

        except Exception as e:
            print(f"SerpApi Error: {e}")
            return []
