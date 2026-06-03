import streamlit as st
from google import genai
from google.genai import types

# 1. Setup the Web Interface Styling
st.set_page_config(page_title="Scrabble Rule Master", page_icon="🔠")
st.title("🔠 Scrabble Rule Master")
st.caption("Your friendly, definitive guide to Scrabble rules, scoring, and vocabulary disputes.")

# 2. Add an input box in the sidebar for your API Key
api_key = st.sidebar.text_input("Enter your Gemini API Key", type="password")

# 3. Define the Scrabble Knowledge Base (Grounding Context)
# This acts as the "textbook" the AI must look at before answering.
SCRABBLE_RULES_CONTEXT = """
OFFICIAL SCRABBLE RULES & KNOWLEDGE BASE:
- Setup: The board has 225 squares. There are 100 tiles total in a standard game.
- Tile Distribution & Values: 
  - Blank tiles (2) = 0 pts (can represent any letter, value stays 0).
  - A, E, I, O, U, L, N, R, S, T = 1 pt.
  - D, G = 2 pts.
  - B, C, M, P = 3 pts.
  - F, H, V, W, Y = 4 pts.
  - K = 5 pts.
  - J, X = 8 pts.
  - Q, Z = 10 pts.
- Gameplay: Players draw 7 tiles. All words played must be 2 or more letters long and found in a standard dictionary. 
- Word placement: The first word must cover the center star (H8). All subsequent words must connect to an existing word on the board.
- Premium Squares: 
  - Light Blue = Double Letter Score (DLS). Dark Blue = Triple Letter Score (TLS).
  - Pink = Double Word Score (DWS). Red = Triple Word Score (TWS).
  - Order of scoring: Letter bonuses are calculated first, then word bonuses are applied to the total.
- Bingo Bonus: Using all 7 tiles from your rack in a single turn awards a flat bonus of 50 points after all other scoring calculations.
- Passing/Exchanging: A player can use their turn to pass, exchange any number of tiles from their rack (if at least 7 tiles remain in the bag), or challenge an opponent's word.
- Challenges: If a challenged word is illegal, the player takes their tiles back and loses their turn. If it is legal, the challenger loses their next turn.
"""

# 4. Initialize Chat History in the Browser's Session Memory
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display previous chat messages from history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# 5. Handle User Input
if prompt := st.chat_input("Ask a Scrabble rule question (e.g., 'How points is Z worth?' or 'What is a Bingo?')"):
    
    # Display user's message immediately
    with st.chat_message("user"):
        st.markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

    # Guard rail: Make sure they provided an API key
    if not api_key:
        st.error("Please enter your Gemini API Key in the sidebar to get an answer!")
    else:
        # Initialize the Google GenAI client
        client = genai.Client(api_key=api_key)
        
        # Craft the instructions combining the knowledge base and the user's question
        system_instruction = (
            "You are an expert Scrabble Arbiter. Your job is to answer questions strictly using the provided Scrabble Rules context. "
            "If the answer cannot be confidently deduced from the context, politely state that you don't know based on the official basic rules. "
            f"Here is your source material:\n{SCRABBLE_RULES_CONTEXT}"
        )

        # Show a loading spinner while waiting for the AI response
        with st.chat_message("assistant"):
            with st.spinner("Consulting the rulebook..."):
                try:
                    response = client.models.generate_content(
                        model='gemini-2.5-flash',
                        contents=prompt,
                        config=types.GenerateContentConfig(
                            system_instruction=system_instruction,
                            temperature=0.2, # Low temperature keeps it precise and factual
                        )
                    )
                    
                    # Render response and save it to history
                    answer = response.text
                    st.markdown(answer)
                    st.session_state.messages.append({"role": "assistant", "content": answer})
                    
                except Exception as e:
                    st.error(f"An error occurred: {e}")
