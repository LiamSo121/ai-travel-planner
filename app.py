import streamlit as st
from dotenv import load_dotenv
import os

# Load environment variables immediately
load_dotenv()

import json
from services.amadeus_client import AmadeusClient
from services.serpapi_client import SerpApiClient
from services.openai_client import OpenAIClient
from services.gmail_client import GmailClient
from services.location_service import LocationService
from datetime import date

st.set_page_config(page_title="מתכנן טיולים AI", layout="wide")

st.title("✈️ מתכנן טיולים AI")
st.markdown("תכנן את ההרפתקה הבאה שלך בעזרת בינה מלאכותית.")

# Sidebar for inputs
with st.sidebar:
    st.header("פרטי הטיול")
    # Origin is hardcoded to TLV (Tel Aviv) as per requirements
    origin = "TLV" 
    destination = st.text_input("יעד (עיר או שדה תעופה)", value="רומא") # Default to Hebrew for demo
    start_date = st.date_input("תאריך התחלה", value=date(2026, 3, 5))
    end_date = st.date_input("תאריך סיום", value=date(2026, 3, 9))
    interests = st.text_area("תחומי עניין ותחביבים", value="מוזיאונים, אוכל, היסטוריה")
    email_address = st.text_input("האימייל שלך (לשליחת התכנית)")
    
    plan_button = st.button("תכנן את הטיול שלי", type="primary")

if plan_button:
    # Instantiate Clients
    amadeus = AmadeusClient()
    serpapi = SerpApiClient()
    openai_client = OpenAIClient()
    location_service = LocationService()

    with st.spinner("מפענח מיקומים..."):
        print(f"\n--- DEBUG: START LOCATION PROCESSING ---")
        print(f"DEBUG: User Input Destination: '{destination}'")

        # 1. Resolve Location (Hebrew -> English + IATA) via OpenAI
        loc_details = location_service.get_location_details(destination)
        
        destination_en = loc_details.get("city", destination)
        dest_code = loc_details.get("iata", "")
        
        print(f"DEBUG: Resolved Destination: {destination_en} ({dest_code})")
        
        # 2. Set Origin (Hardcoded)
        origin_en = "Tel Aviv"
        origin_airport = "TLV"
        
        # 3. Validate Codes
        if not location_service.validate_iata_code(dest_code):
            st.error(f"שגיאה: לא הצלחנו למצוא קוד שדה תעופה תקין עבור '{destination}'. אנא נסה שם עיר אחר.")
            st.stop()
            
        st.info(f"מחפש עבור: {origin_en} ({origin_airport}) ⬅ {destination_en} ({dest_code})")
        print(f"--- DEBUG: END LOCATION PROCESSING ---\n")

    with st.spinner("מחפש טיסות (Google Flights) ומלונות (Amadeus)..."):
        # Search Flights via SerpApi
        flights = serpapi.search_flights(
            origin=origin_airport,
            destination=dest_code,
            departure_date=start_date.strftime("%Y-%m-%d"),
            return_date=end_date.strftime("%Y-%m-%d")
        )
        
        # Search hotels using Amadeus (still good for hotels)
        hotels = amadeus.search_hotels(city_code=dest_code)
        
        # Check for empty results
        flight_count = len(flights)
        hotel_count = len(hotels)
        
        if flight_count == 0 and hotel_count == 0:
            st.error(f"לא נמצאו טיסות או מלונות עבור {destination_en}. אנא נסה יעד אחר או תאריכים אחרים.")
            st.stop()
        elif flight_count == 0:
            st.warning(f"לא נמצאו טיסות בזמן אמת ל-{destination_en}. הטיסות שיוצגו למטה הן הערכות מבוססות AI (לא אמיתיות).")
        elif hotel_count == 0:
            st.warning(f"לא נמצאו מלונות בזמן אמת ב-{destination_en}. המלונות שיוצגו למטה הם המלצות AI.")
        else:
            st.success(f"נמצאו {flight_count} טיסות ו-{hotel_count} מלונות.")
        
    with st.spinner("מייצר מסלול טיול עם AI..."):
        # 2. OpenAI Generation
        trip_plan = openai_client.generate_itinerary(
            destination_en, # Use English name for better generation context 
            str(start_date), 
            str(end_date), 
            interests, 
            flights, 
            hotels
        )
    if trip_plan:
        st.session_state['trip_plan'] = trip_plan
        st.success("תכנית הטיול נוצרה בהצלחה!")
        
        # --- DEBUG PRINT TO TERMINAL ---
        print("\n" + "="*50)
        try:
            flight_count = len(flights)
        except:
            flight_count = 0
        print(f"DEBUG: SerpApi Found {flight_count} Flights and {len(hotels)} Hotels")
        print("="*50)
        print("DEBUG: Generated Trip Plan JSON:")
        print(json.dumps(trip_plan, indent=2))
        print("="*50 + "\n")
        # -------------------------------

# Display Plan
if 'trip_plan' in st.session_state:
    plan = st.session_state['trip_plan']
    
    st.header(f"טיול ל-{destination}")
    st.info(plan.get('summary', ''))
    
    col1, col2 = st.columns(2)
    
    # --- CSS STYLING (RTL) ---
    st.markdown("""
    <style>
    .stApp {
        direction: rtl;
        text-align: right;
    }
    .card {
        background-color: #ffffff;
        border-radius: 10px;
        padding: 20px;
        margin-bottom: 15px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        transition: transform 0.2s, box-shadow 0.2s;
        border: 1px solid #e0e0e0;
        direction: rtl;
        text-align: right;
    }
    .card:hover {
        transform: translateY(-5px);
        box-shadow: 0 10px 20px rgba(0,0,0,0.15);
    }
    .card h4 {
        margin-top: 0;
        color: #2c3e50;
    }
    .card p {
        color: #555;
        font-size: 0.95em;
        margin: 5px 0;
    }
    .price-tag {
        background-color: #e8f5e9;
        color: #2e7d32;
        padding: 4px 8px;
        border-radius: 4px;
        font-weight: bold;
        float: left; /* Left for RTL */
    }
    .rating {
        color: #f1c40f;
        font-weight: bold;
    }
    /* Adjust sidebar for RTL if possible, though Streamlit sidebar is tricky */
    </style>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("טיסות")
        for f in plan.get('flights', []):
            airline = f.get('airline', 'חברת תעופה לא ידועה')
            dep = f.get('departure_datetime', 'N/A')
            arr = f.get('arrival_datetime', 'N/A')
            price = f.get('price', 'N/A')
            duration = f.get('duration', '')
            stops = f.get('stops', '')
            
            st.markdown(f"""
            <div class="card">
                <span class="price-tag">{price}</span>
                <h4>✈️ {airline}</h4>
                <p><strong>הלוך:</strong> {dep} ⬅ {arr}</p>
                {f'<p><strong>חזור:</strong> {f.get("return_departure_datetime", "")} ⬅ {f.get("return_arrival_datetime", "")}</p>' if f.get('return_departure_datetime') else ''}
                <p>⏱️ {duration} • {stops}</p>
                <p style="margin-top: 10px;"><a href="{f.get('booking_link', '#')}" target="_blank" style="text-decoration: none; background-color: #007bff; color: white; padding: 5px 10px; border-radius: 5px; font-size: 0.9em;">הזמן טיסה 🔗</a></p>
            </div>
            """, unsafe_allow_html=True)
            
    with col2:
        st.subheader("מלונות")
        for h in plan.get('hotels', []):
            name = h.get('name', 'מלון לא ידוע')
            area = h.get('area', 'אזור לא ידוע')
            price = h.get('estimated_price_range', 'N/A')
            rating = h.get('rating', 'N/A')
            features = h.get('features', '')
            
            st.markdown(f"""
            <div class="card">
                <span class="price-tag">{price}</span>
                <h4>🏨 {name}</h4>
                <p>📍 {area}</p>
                <p><span class="rating">★ {rating}</span> • {features}</p>
            </div>
            """, unsafe_allow_html=True)
            
    st.subheader("תכנית יומית")
    for day in plan.get('daily_plan', []):
        date_label = day.get('date', 'יום')
        title = day.get('title', 'פעילויות')
        with st.expander(f"{date_label}: {title}"):
            if 'activities' in day and isinstance(day['activities'], list):
                for activity in day['activities']:
                    st.write(f"- {activity}")
            else:
                st.write(f"**בוקר:** {day.get('morning', '')}")
                st.write(f"**צהריים:** {day.get('afternoon', '')}")
                st.write(f"**ערב:** {day.get('evening', '')}")
            
    with st.expander("הצג תכנית גולמית (Debug)"):
        st.json(plan)
            
    # Email Section
    st.divider()
    st.subheader("שלח למייל")
    
    import os
    from services.pdf_generator import PDFGenerator
    
    if os.path.exists('credentials.json'):
        if st.button("שלח מייל"):
            if email_address:
                with st.spinner("מייצר PDF ושולח מייל..."):
                    # 1. Generate PDF
                    pdf_gen = PDFGenerator()
                    pdf_path = pdf_gen.create_itinerary_pdf(plan)
                    
                    # 2. Construct Robust HTML Body (Hebrew/RTL)
                    html_body = f"""
                    <div dir="rtl" style="text-align: right;">
                        <h2>הטיול שלך ל-{destination}</h2>
                        <p>{plan.get('summary', '')}</p>
                        <hr>
                        <h3>טיסות</h3>
                        <ul>
                    """
                    for f in plan.get('flights', []):
                        html_body += f"<li><strong>{f.get('airline', 'Flight')}</strong>: {f.get('departure_datetime', '')} ⬅ {f.get('arrival_datetime', '')} ({f.get('price', '')})</li>"
                    
                    html_body += "</ul><h3>מלונות</h3><ul>"
                    for h in plan.get('hotels', []):
                        html_body += f"<li><strong>{h.get('name', 'Hotel')}</strong>: {h.get('area', '')} - {h.get('estimated_price_range', '')}</li>"
                    
                    html_body += "</ul><h3>תכנית יומית</h3>"
                    for day in plan.get('daily_plan', []):
                        html_body += f"<h4>{day.get('date', '')}: {day.get('title', '')}</h4><ul>"
                        if 'activities' in day and isinstance(day['activities'], list):
                            for act in day['activities']:
                                html_body += f"<li>{act}</li>"
                        else:
                            html_body += f"<li>בוקר: {day.get('morning', '')}</li>"
                            html_body += f"<li>צהריים: {day.get('afternoon', '')}</li>"
                            html_body += f"<li>ערב: {day.get('evening', '')}</li>"
                        html_body += "</ul>"
                        
                    html_body += "<p><em>ראה את ה-PDF המצורף לפרטים מלאים.</em></p></div>"

                    # 3. Send Email
                    gmail = GmailClient()
                    if gmail.authenticate(): # Ensure authenticated
                        if gmail.send_email(email_address, f"תכנית טיול: {destination}", html_body, pdf_path):
                            st.success(f"המייל נשלח ל-{email_address} עם קובץ PDF!")
                        else:
                            st.error("שליחת המייל נכשלה.")
                    else:
                        st.error("אימות נכשל.")
            else:
                st.warning("אנא הזן כתובת אימייל בסרגל הצד.")
    else:
        st.warning("⚠️ `credentials.json` לא נמצא. שליחת מייל מבוטלת.")
        st.info("כדי לאפשר שליחת מייל, שים את קובץ האישורים של Google Cloud בתיקיית השורש.")

