from fpdf import FPDF
import os

class PDFGenerator:
    def create_itinerary_pdf(self, plan, filename="itinerary.pdf"):
        pdf = FPDF()
        pdf.add_page()
        
        # Title
        pdf.set_font("Arial", "B", 24)
        pdf.cell(0, 10, "Travel Itinerary", ln=True, align="C")
        pdf.ln(10)
        
        # Summary
        pdf.set_font("Arial", "B", 14)
        pdf.cell(0, 10, "Trip Summary", ln=True)
        pdf.set_font("Arial", "", 12)
        pdf.multi_cell(0, 10, plan.get('summary', ''))
        pdf.ln(5)
        
        # Flights
        pdf.set_font("Arial", "B", 14)
        pdf.cell(0, 10, "Flights", ln=True)
        pdf.set_font("Arial", "", 10)
        for f in plan.get('flights', []):
            airline = f.get('airline', 'Unknown')
            dep = f.get('departure_datetime', '')
            arr = f.get('arrival_datetime', '')
            price = f.get('price', '')
            pdf.multi_cell(0, 8, f"{airline}: {dep} -> {arr} ({price})")
        pdf.ln(5)
        
        # Hotels
        pdf.set_font("Arial", "B", 14)
        pdf.cell(0, 10, "Hotels", ln=True)
        pdf.set_font("Arial", "", 10)
        for h in plan.get('hotels', []):
            name = h.get('name', 'Unknown')
            area = h.get('area', '')
            price = h.get('estimated_price_range', '')
            pdf.multi_cell(0, 8, f"{name} ({area}) - {price}")
        pdf.ln(5)
        
        # Daily Plan
        pdf.set_font("Arial", "B", 14)
        pdf.cell(0, 10, "Daily Plan", ln=True)
        pdf.set_font("Arial", "", 10)
        for day in plan.get('daily_plan', []):
            date = day.get('date', '')
            title = day.get('title', '')
            pdf.set_font("Arial", "B", 11)
            pdf.cell(0, 8, f"{date}: {title}", ln=True)
            pdf.set_font("Arial", "", 10)
            
            if 'activities' in day and isinstance(day['activities'], list):
                for act in day['activities']:
                    pdf.multi_cell(0, 6, f"- {act}")
            else:
                pdf.multi_cell(0, 6, f"Morning: {day.get('morning', '')}")
                pdf.multi_cell(0, 6, f"Afternoon: {day.get('afternoon', '')}")
                pdf.multi_cell(0, 6, f"Evening: {day.get('evening', '')}")
            pdf.ln(3)
            
        pdf.output(filename)
        return os.path.abspath(filename)
