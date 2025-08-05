from flask import Flask, render_template, jsonify, request
from src.helper import download_hugging_face_embeddings
from langchain_pinecone import PineconeVectorStore
from langchain_groq import ChatGroq
from langchain.chains import create_retrieval_chain
from langchain.chains.combine_documents import create_stuff_documents_chain
from dotenv import load_dotenv
from src.prompt import get_prompt_template
from src.templates import get_followup_response, get_random_response
import os
import random
import re

app = Flask(__name__)

# Load environment variables
load_dotenv()
PINECONE_API_KEY = os.getenv('PINECONE_API_KEY')
GROQ_API_KEY = os.getenv('GROQ_API_KEY')

# Setup embeddings and retriever
embeddings = download_hugging_face_embeddings()
index_name = "mental-health-chatbot"
docsearch = PineconeVectorStore.from_existing_index(
    index_name=index_name,
    embedding=embeddings
)
retriever = docsearch.as_retriever(search_type="similarity", search_kwargs={"k": 3})

# Setup LLM
chatModel = ChatGroq(
    model_name="llama3-70b-8192",
    groq_api_key=GROQ_API_KEY
)

# Store mood and stress level globally (for demo)
user_context = {"mood": "", "stress": ""}

# Conversation state tracking
conversation_state = {
    "followup_count": 0,
    "last_entity": None,
    "last_message": "",
    "conversation_history": []
}

# Template responses are now imported from src.templates

def preprocess_user_input(user_input, last_message):
    """Basic coreference resolution"""
    if not last_message:
        return user_input
    
    # Simple pronoun replacement
    pronouns_map = {
        "she": ["girlfriend", "wife", "mother", "sister", "friend"],
        "he": ["boyfriend", "husband", "father", "brother", "friend"],
        "they": ["friends", "family", "people"],
        "it": ["situation", "problem", "issue", "thing"]
    }
    
    user_input_lower = user_input.lower()
    last_message_lower = last_message.lower()
    
    for pronoun, entities in pronouns_map.items():
        if pronoun in user_input_lower:
            for entity in entities:
                if entity in last_message_lower:
                    # Replace pronoun with the entity
                    user_input = re.sub(rf'\b{pronoun}\b', f"my {entity}", user_input, flags=re.IGNORECASE)
                    break
    
    return user_input

def generate_followup(user_input, mood):
    """Generate dynamic follow-up responses based on conversation state"""
    mood = mood.lower() if mood else "okay"
    
    # Use the new template system
    response = get_followup_response(conversation_state["followup_count"])
    conversation_state["followup_count"] += 1
    return response

def initial_message(mood: str, stress: int):
    mood = (mood or "").lower()
    stress = int(stress) if stress is not None else 5

    if stress >= 6:
        if mood == "sad":
            return [
                "I'm really sorry you're feeling low 💙 You're not alone.",
                "Here's something that might help:\n• Try writing down your thoughts\n• Listen to a calming song",
                "I'm right here — want to talk about what's been on your mind?"
            ]
        elif mood == "anxious":
            return [
                "Take a deep breath 🤍 I know anxious thoughts can be overwhelming.",
                "Here's something that might help:\n• Try a grounding exercise (focus on 5 things you can see, 4 you can touch, etc.)\n• Breathe slowly and deeply",
                "Tell me what's worrying you, I'm here to help you through it."
            ]
        elif mood == "angry":
            return [
                "It sounds like you've had a rough time 😤 and that frustration needs space.",
                "Here's something that might help:\n• Take a few deep breaths\n• Scribble your feelings on paper",
                "I'm listening. Want to share what triggered the anger?"
            ]
        elif mood == "happy":
            return [
                "Yay! I'm really glad to hear you're feeling good today 😄",
                "Here's something you can do:\n• Share what made your day so positive\n• Spread the good vibes to someone else",
                "Let's make the most of this moment together!"
            ]
        elif mood == "okay":
            return [
                "Thanks for checking in 😊 It's great to hear from you.",
                "Here's something that might help:\n• Talk about anything that's been on your mind\n• Reflect on one good thing from your week",
                "I'm here for you whenever you're ready to talk."
            ]
        else:
            return [
                "Hey, I can sense you're under some stress 💛 That's completely okay.",
                "Here's something that might help:\n• Take a deep breath\n• Try a quick 2-minute calm technique",
                "Tell me what's been weighing on you, I'm here with you."
            ]
    # For lower stress (<6): just a soft single-line mood-based response
    if mood == "sad":
        return ["I'm really sorry you're feeling low 💙 I'm right here with you."]
    elif mood == "anxious":
        return ["You're not alone 🤍 Let's take it one step at a time together."]
    elif mood == "angry":
        return ["That sounds frustrating 😤 It's okay to vent, I'm here to listen."]
    elif mood == "happy":
        return ["That's awesome! 😄 I'd love to hear more about it!"]
    elif mood == "okay":
        return ["Thanks for checking in 😊 Let's chat about your day if you'd like."]
    return ["I'm here for you, whatever you're feeling today 💬"]

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/chat')
def chat_page():
    return render_template('chat.html')

@app.route('/tech')
def tech_page():
    return render_template('tech.html')

@app.route('/research')
def research_page():
    return render_template('research.html')

@app.route("/start", methods=["POST"])
def start_chat():
    data = request.get_json(force=True)
    mood = data.get("mood", "default")
    stress = data.get("stress", 5)
    try:
        stress = int(stress)
    except Exception:
        stress = 5
    user_context["mood"] = mood
    user_context["stress"] = stress
    
    # Reset conversation state for new chat
    conversation_state["followup_count"] = 0
    conversation_state["last_entity"] = None
    conversation_state["last_message"] = ""
    conversation_state["conversation_history"] = []
    
    first_lines = initial_message(mood, stress)
    return jsonify({"response": first_lines})

@app.route("/get", methods=["POST"])
def chat():
    msg = request.form["msg"]

    # Mood or stress input
    if msg.startswith("mood:"):
        user_context["mood"] = msg.split(":")[1].strip()
        return "Mood received"
    elif msg.startswith("stress:"):
        user_context["stress"] = msg.split(":")[1].strip()
        return "Stress level received"

    print("User Input:", msg)
    print("User Mood:", user_context["mood"])
    print("User Stress:", user_context["stress"])

    # Preprocess user input for coreference resolution
    processed_msg = preprocess_user_input(msg, conversation_state["last_message"])
    print("Processed Input:", processed_msg)

    # Retrieve relevant documents
    retrieved_docs = retriever.invoke(processed_msg)
    context = "\n".join([doc.page_content for doc in retrieved_docs])

    # Add conversation history to context for memory
    if conversation_state["conversation_history"]:
        history_context = "\n".join([
            f"User: {exchange['user']}\nBot: {exchange['bot']}"
            for exchange in conversation_state["conversation_history"][-3:]  # Last 3 exchanges
        ])
        context = f"Recent conversation:\n{history_context}\n\nCurrent context:\n{context}"

    # Build system prompt and chain
    prompt = get_prompt_template(user_context["mood"] or "default")
    question_answer_chain = create_stuff_documents_chain(chatModel, prompt)
    
    # Create retrieval chain without memory parameter
    rag_chain = create_retrieval_chain(retriever, question_answer_chain)

    # Get response
    response = rag_chain.invoke({"input": processed_msg, "context": context})
    bot_response = response["answer"]
    print("Bot Response:", bot_response)

    # Update conversation state
    conversation_state["last_message"] = msg
    conversation_state["conversation_history"].append({"user": msg, "bot": bot_response})
    
    # Limit conversation history to last 10 exchanges
    if len(conversation_state["conversation_history"]) > 10:
        conversation_state["conversation_history"] = conversation_state["conversation_history"][-10:]

    return str(bot_response)

if __name__ == '__main__':
    app.run(host="0.0.0.0", port=8080, debug=True)
