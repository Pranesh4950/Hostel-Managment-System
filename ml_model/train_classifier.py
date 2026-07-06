import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
import joblib
import random

# Define categories and sample complaints
categories = {
    "Electricity": [
        "No electricity in room", "Bulb not working", "Fan is not working", "Switch is broken",
        "Power cut in building", "Short circuit in the wall", "Lights keep flickering",
        "AC is not turning on", "TV stopped working due to power", "Charger not working in socket"
    ],
    "Plumbing": [
        "Water tap is leaking", "No water in bathroom", "Toilet is clogged", "Shower is broken",
        "Pipe burst in kitchen", "Water isn't coming", "Drain is blocked", "Low water pressure",
        "Flush is not working", "Water leakage in ceiling"
    ],
    "Cleanliness": [
        "Room is dirty", "Dustbin not cleaned", "Bathroom smells bad", "Floor is not mopped",
        "Ceiling has cobwebs", "Bed sheets are dirty", "Table is dusty", "Walls have stains",
        "Room has foul smell", "Window panes are not clean"
    ],
    "Internet": [
        "Wi-Fi is not working", "No internet connection", "Slow internet speed",
        "Cannot connect to Wi-Fi", "Router keeps disconnecting", "Wi-Fi signal is weak",
        "Internet is unstable", "Website not loading", "Cannot attend online class", "Ping is too high"
    ],
    "Furniture": [
        "Chair is broken", "Table leg is unstable", "Bed is making noise", "Cupboard handle is broken",
        "Drawer won't open", "Sofa is torn", "Shelf is bent", "Furniture is dusty",
        "Table is shaking", "Desk is cracked"
    ]
}

# Generate ~500 complaints
complaints = []
labels = []

for category, examples in categories.items():
    for _ in range(100):  # 100 random complaints per category
        complaints.append(random.choice(examples))
        labels.append(category)

# Create DataFrame
df = pd.DataFrame({
    'complaint': complaints,
    'category': labels
})

# Train the model using Pipeline
model = Pipeline([
    ('tfidf', TfidfVectorizer()),
    ('clf', MultinomialNB())
])

model.fit(df['complaint'], df['category'])

# Save the model
joblib.dump(model, 'complaint_classifier.pkl')

print("✅ Model trained and saved as 'complaint_classifier.pkl'")