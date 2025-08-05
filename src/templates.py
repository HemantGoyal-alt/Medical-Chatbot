import random

# Response templates for different conversation scenarios

FOLLOWUP_TEMPLATES = {
    "first_interaction": [
        "That must feel heavy 💙. Want to share a bit more?",
        "Thanks for sharing that with me. I'm listening 🤍",
        "I hear you. You're not alone in this. 💬"
    ],
    "second_interaction": [
        "I can see this is really affecting you 💙. Tell me more about how you're feeling.",
        "Your feelings are completely valid 🤍. What's been the hardest part?",
        "I'm here to listen 💬. What would be most helpful for you right now?"
    ],
    "empathetic": [
        "I understand this is really difficult 💙.",
        "You're showing such strength by talking about this 🤍.",
        "It's okay to feel this way. I'm here with you 💬.",
        "Thank you for trusting me with this 💙.",
        "You're not alone in this journey 🤍."
    ]
}

MOOD_RESPONSES = {
    "sad": [
        "I can hear the pain in your words 💙.",
        "That must feel really heavy… I'm here for you 🤍.",
        "Your feelings are valid, and I'm listening 💙.",
        "It's okay to not be okay. I'm here with you 🤍.",
        "Your sadness is real, and so is my care for you 💙."
    ],
    "anxious": [
        "Anxiety can be so overwhelming 🤍. You're not alone.",
        "Take a deep breath with me. We'll get through this together 💙.",
        "Your worries are real, and I'm here to help you through them 🤍.",
        "One step at a time. We'll figure this out together 💙.",
        "Your anxiety doesn't define you. You're stronger than you know 🤍."
    ],
    "angry": [
        "It's okay to feel angry 😤. Your feelings are valid.",
        "That frustration is real, and I hear you 💙.",
        "Letting it out can be the first step to feeling better 🤍.",
        "Your anger is justified. I'm here to listen 💙.",
        "It's okay to be upset. Your feelings matter 😤."
    ],
    "happy": [
        "That's wonderful! 😄 I'm so glad to hear that!",
        "Your joy is contagious! Keep spreading those good vibes 💫.",
        "What a beautiful moment! I'm happy for you 😊.",
        "That's amazing! Let's celebrate this together! 🎉",
        "Your happiness brings me joy too! 😄"
    ],
    "okay": [
        "Thanks for checking in 😊. How are you really feeling?",
        "It's good to hear from you. What's on your mind? 💬",
        "I'm here whenever you want to talk 🤍.",
        "How can I support you today? 💙",
        "I appreciate you reaching out 😊."
    ]
}

VALIDATION_RESPONSES = [
    "Your feelings are completely valid 💙.",
    "It's okay to feel this way 🤍.",
    "You have every right to feel this 💙.",
    "Your emotions are real and important 🤍.",
    "I believe you, and I'm here for you 💙."
]

SUPPORT_RESPONSES = [
    "I'm here for you, no matter what 💙.",
    "You don't have to go through this alone 🤍.",
    "I'm listening, and I care about you 💙.",
    "You're not alone in this 🤍.",
    "I'm here to support you through this 💙."
]

def get_random_response(category, mood=None):
    """Get a random response from the specified category"""
    if category == "mood" and mood:
        return random.choice(MOOD_RESPONSES.get(mood.lower(), MOOD_RESPONSES["okay"]))
    elif category == "followup":
        return random.choice(FOLLOWUP_TEMPLATES["empathetic"])
    elif category == "validation":
        return random.choice(VALIDATION_RESPONSES)
    elif category == "support":
        return random.choice(SUPPORT_RESPONSES)
    else:
        return random.choice(MOOD_RESPONSES["okay"])

def get_followup_response(count):
    """Get appropriate followup response based on interaction count"""
    if count == 0:
        return random.choice(FOLLOWUP_TEMPLATES["first_interaction"])
    elif count == 1:
        return random.choice(FOLLOWUP_TEMPLATES["second_interaction"])
    else:
        return random.choice(FOLLOWUP_TEMPLATES["empathetic"]) 