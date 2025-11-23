import os
from amadeus import Client, ResponseError

class AmadeusClient:
    def __init__(self):
        self.amadeus = Client(
            client_id=os.getenv('AMADEUS_CLIENT_ID'),
            client_secret=os.getenv('AMADEUS_CLIENT_SECRET')
        )

    def get_location_code(self, keyword, subtype=None):
        """
        Resolves a city/airport name to an IATA code.
        subtype: "AIRPORT" or "CITY" to filter results.
        """
        try:
            print(f"DEBUG: Amadeus get_location_code searching for: '{keyword}' (Type: {subtype})")
            response = self.amadeus.reference_data.locations.get(
                keyword=keyword,
                subType=subtype if subtype else AmadeusClient.LOCATION_TYPES
            )
            print(f"DEBUG: Amadeus Response Data: {response.data}")
            if response.data:
                return response.data[0]['iataCode']
            print("DEBUG: No data found in Amadeus response.")
            return keyword # Fallback to input if no match
        except ResponseError as error:
            print(f"Amadeus Location Error: {error}")
            return keyword

    LOCATION_TYPES = "CITY,AIRPORT"

    def search_flights(self, origin, destination, departure_date, return_date=None):
        """
        Search for flights using Amadeus Flight Offers Search API.
        Supports Round-Trip if return_date is provided.
        """
        try:
            params = {
                'originLocationCode': origin,
                'destinationLocationCode': destination,
                'departureDate': departure_date,
                'adults': 1,
                'max': 50, # Increased from 5 to 50 to find cheaper options
                'currencyCode': 'ILS' # Request price in ILS if possible, though Amadeus might default to EUR
            }
            if return_date:
                params['returnDate'] = return_date

            print(f"DEBUG: Amadeus Flight Search Params: {params}")
            response = self.amadeus.shopping.flight_offers_search.get(**params)
            
            # Client-side sorting by price (cheapest first)
            if response.data:
                sorted_flights = sorted(response.data, key=lambda x: float(x['price']['total']))
                response.data = sorted_flights[:10] # Keep top 10 cheapest
                
            return response # Return full response to access .data and .result['dictionaries']
        except ResponseError as error:
            print(f"Amadeus Flight Error: {error.code} - {error.response.status_code}")
            print(f"Amadeus Error Body: {error.response.body}")
            return []

    def search_hotels(self, city_code):
        """
        Search for hotels in a city.
        Note: Amadeus Hotel Search usually requires city code or geocode.
        We will use city code for simplicity.
        """
        try:
            # First, get hotels in the city (Hotel List)
            print(f"DEBUG: Amadeus Hotel Search City Code: {city_code}")
            response = self.amadeus.reference_data.locations.hotels.by_city.get(
                cityCode=city_code
            )
            return response.data[:5] # Return top 5 hotels
        except ResponseError as error:
            print(f"Amadeus Hotel Error: {error.code} - {error.response.status_code}")
            print(f"Amadeus Error Body: {error.response.body}")
            return []
