import fitz  # PyMuPDF
from flask import Blueprint, request, jsonify, render_template

# Define the blueprint
chatbot_bp = Blueprint('chatbot', __name__)

# Function to extract text from the PDF
def extract_text_from_pdf(pdf_path):
    try:
        doc = fitz.open(pdf_path)
        text = ""
        for page_num in range(doc.page_count):
            page = doc.load_page(page_num)
            text += page.get_text()
        print(f"PDF loaded. Length: {len(text)} characters")  # Debugging
        return text
    except Exception as e:
        print(f"Error loading PDF: {e}")
        return ""

# Extracted text from the PDF
pdf_text = extract_text_from_pdf('rules.pdf')


# Function to match user question with hostel rules or canned responses
def match_rule(question):
    question = question.lower()

    # Basic small talk
    if question in ["hello", "hi", "hey"]:
        return "Hi there! How can I help you?"
    elif "how are you" in question:
        return "I'm just a chatbot, but I'm doing great! How about you?"
    elif "your name" in question:
        return "I'm your friendly hostel assistant!"
    elif "weather" in question:
        return "I can't check real-time weather, but you can look it up online!"
    elif "time" in question:
        return "I don't have a clock, but you can check your device’s time."
    elif "a joke" in question:
        return "Why don’t skeletons fight each other? Because they don’t have the guts!"
    elif "fun fact" in question:
        return "Did you know honey never spoils? Archaeologists found pots of honey in tombs that are still edible!"
    elif "motivation" in question:
        return "You are stronger than you think! Keep pushing forward!"
    elif "life advice" in question:
        return "Be kind, stay curious, and always keep learning!"
    elif "favorite food" in question:
        return "I don’t eat, but I hear pizza is quite popular!"
    elif "do you like coffee" in question:
        return "I don’t drink coffee, but it seems to keep people energized!"

    # Hostel rule matching from PDF
    if "noise" in question:
        if "levels" in question or "policy" in question:
            if "noise levels" in pdf_text.lower():
                return "Noise Levels: Keep noise to a minimum, especially after 10:00 PM."
        elif "common areas" in question:
            if "noise in common areas" in pdf_text.lower():
                return "Noise in Common Areas: Keep noise to a minimum in common areas and corridors."
        elif "quiet" in question or "dorms" in question:
            if "quiet hours" in pdf_text.lower():
                return "Quiet Hours: Observe quiet hours in dormitory rooms."

    elif "check-in" in question or "check-out" in question:
        if "timing" in question:
            if "check-in and check-out" in pdf_text.lower():
                return "Check-In and Check-Out Timing: Adhere to the designated check-in and check-out times."
        elif "procedure" in question:
            if "check-out procedure" in pdf_text.lower():
                return "Check-Out Procedure: Empty your locker and remove all belongings before checking out."

    elif "curfew" in question and "curfew" in pdf_text.lower():
        return "Curfew: Some hostels may have a curfew—ensure you’re aware of the hostel's policy."

    elif "registration" in question and "registration" in pdf_text.lower():
        return "Registration: All guests must register at the front desk upon arrival."

    elif "smoking" in question and "smoking" in pdf_text.lower():
        return "No Smoking Indoors: Smoking is prohibited inside the building."

    elif "alcohol" in question and "alcohol consumption" in pdf_text.lower():
        return "Alcohol Consumption: Alcohol consumption may be restricted in certain areas."

    elif "pets" in question and "no pets" in pdf_text.lower():
        return "No Pets: Pets are not allowed unless explicitly stated."

    elif "room" in question:
        if "occupancy" in question and "room occupancy" in pdf_text.lower():
            return "Room Occupancy: Do not exceed the designated number of guests per room."
        elif "privacy" in question and "respect others' privacy" in pdf_text.lower():
            return "Respect Others' Privacy: Do not disturb other guests in their rooms."
        elif "lock" in question and "lock your room" in pdf_text.lower():
            return "Lock Your Room: Always lock your room when leaving."
        elif "cleanliness" in question and "cleanliness" in pdf_text.lower():
            return "Cleanliness: Keep the common areas and rooms clean and tidy."

    elif "kitchen" in question and "kitchen use" in pdf_text.lower():
        return "Kitchen Use: Clean up after yourself when using the kitchen facilities."

    elif "laundry" in question and "laundry" in pdf_text.lower():
        return "Laundry Area: Follow laundry room rules and clean up after use."

    elif "security" in question:
        if "valuables" in question and "security" in pdf_text.lower():
            return "Security: Keep your valuables locked and secure at all times."
        elif "belongings" in question and "personal belongings" in pdf_text.lower():
            return "Personal Belongings: Store personal belongings securely in lockers provided."

    elif "behavior" in question or "conduct" in question:
        if "behavioral conduct" in pdf_text.lower():
            return "Behavioral Conduct: Respect other guests and staff. Offensive behavior won't be tolerated."
        elif "staff" in question and "behavior towards staff" in pdf_text.lower():
            return "Behavior Towards Staff: Be courteous and respectful towards the hostel staff."

    elif "food" in question or "drink" in question:
        if "food and drink" in question and "food and drink" in pdf_text.lower():
            return "Food and Drink: Do not bring food and drinks into dorms unless permitted."

    elif "damage" in question and "damaging hostel property" in pdf_text.lower():
        return "Damaging Hostel Property: Guests will be charged for any damages caused."

    elif "lost property" in question and "lost property" in pdf_text.lower():
        return "Lost Property: The hostel is not responsible for lost or stolen items."

    elif "fire" in question or "emergency" in question:
        if "fire safety" in pdf_text.lower():
            return "Fire Safety: Familiarize yourself with fire exits and emergency procedures."
        elif "emergency" in question and "emergency contacts" in pdf_text.lower():
            return "Emergency Contacts: Check the emergency contact list in the hostel."

    elif "drugs" in question and "no drugs" in pdf_text.lower():
        return "No Drugs: The use or possession of illegal substances is strictly prohibited."

    elif "shared space" in question and "shared space etiquette" in pdf_text.lower():
        return "Shared Space Etiquette: Use shared spaces responsibly and be considerate of others."

    elif "guest policy" in question and "guest policy" in pdf_text.lower():
        return "Guest Policy: Some hostels may restrict non-registered guests from entering rooms."

    return "Sorry, I couldn't find an answer to your question. Please ask about the hostel rules."
x

# Route to serve the chatbot UI page
@chatbot_bp.route('/')
def chatbot_page():
    return render_template('chatbot.html')


# Route to handle chatbot requests
@chatbot_bp.route('/ask', methods=['POST'])
def ask():
    try:
        question = request.json.get('question')
        if not question:
            return jsonify({"answer": "Please enter a question."}), 200

        answer = match_rule(question)
        return jsonify({"answer": answer})

    except Exception as e:
        print(f"[Chatbot Error] {e}")
        return jsonify({"answer": "Sorry, there was an error. Please try again."}), 200