import os
import streamlit as st
import random
from dotenv import load_dotenv
from google import genai

api_key = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=api_key) if api_key is not None else None
# ============================================================
# PAGE SETUP AND GAME SETUP
# ============================================================

st.set_page_config(page_title="A Soul for the Taking", page_icon= "🕯️", layout="centered")

st.title("👻 A SOUL FOR THE TAKING! 👻")
st.subheader("One Invitation. One terrible Fate.")

if "game_started" not in st.session_state:
    st.session_state.game_started = False

def start_game(name):
    st.session_state.game_started = True
    st.session_state.player_name = name
    st.session_state.health = 20
    st.session_state.max_health = 20
    st.session_state.inventory = []
    st.session_state.rooms = ["Entrance Hall", "Forgotten Library", "Haunted Ballroom", "Abandoned Kitchen", "Lord's Bedroom", "Secret Passageway", "Ritual Room"]
    st.session_state.room_number = 0
    st.session_state.result_type = ""
    st.session_state.result_message = ""
    st.session_state.result_value = ""
    st.session_state.action_complete = False

def restart_game():
    st.session_state.clear()
    st.rerun()

def move_on():
    st.session_state.room_number += 1
    st.session_state.action_complete = False
    st.session_state.result_type = ""
    st.session_state.result_message = ""
    st.session_state.result_value = ""
    st.rerun


def current_room():
    return st.session_state[st.session_state.room_number]

def generate_story(room, action, outcome, fallback):
    if client is None:
        return fallback, "No API Key Found."
    inventory_text = ", ".join(st.session_state.inventory)
    prompt = f"""You are a narrator for a gothic, dark and mysterious adventure game.
    Player: {st.session_state.player_name}
    Room: {room}
    Health: {st.session_state.health} / {st.session_state.max_health}
    Inventory: {inventory_text}
    Action: {action}
    Outcome: {outcome}
    Describe what happens in 40 to 60 words.
    Use second person.
    Use atmospheric gothic intense fantasy language.
    Do not change the outcome.
    Do not change health or inventory.
    Do not introduce new choices."""

    try:
        interaction = client.interactions.create(
            model="gemini-3.5-flash-lite",
            input=prompt,
            generation_config={"thinking_level": "minimal"})
        if interaction.output_text:
            return interaction.output_text
        return fallback
    except Exception as error:
        st.error(f"Gemini Error: {error}")
        

# ============================================================
# REUSABLE FUCTIONS:
# ============================================================
def show_room(title, description):
    st.header(title)
    st.subheader(description)

def show_player_info():
    st.subheader(f"Name: {st.session_state.player_name}")
    left_column, right_column = st.columns(2)
    with left_column:
        healthBar = st.progress(st.session_state.health / st.session_state.max_health, text=f"Health: {st.session_state.health}/{st.session_state.max_health}",)
    with right_column:
        with st.expander("Inventory"):
            for item in st.session_state.inventory:
                st.write(item)
    st.caption(
        f"Room {st.session_state.room_number + 1} "
        f"of {len(st.session_state.rooms)}")
    st.divider()

def set_results(result_type, message, value=""):
    st.session_state.result_type = result_type
    st.session_state.result_message = message
    st.session_state.result_value = value
    st.session_state.action_complete = True
    st.rerun()

def show_results():
    result = st.session_state.result_type
    message = st.session_state.result_message
    value = st.session_state.result_value
    if result == "item":
        st.success(f"📝 ACQUIRED: {value}" )
        st.write(message)
    elif result == "damage":
        st.error(f"🩸 DAMAGE: You lose {value} HP")
    elif result == "heal":
        st.success(f"✚ HEALED: you recover {value} HP")
    else:
        st.info(message)

def show_move_on_button(text ="Move On"):
    if st.button(text):
        move_on()

def add_item(item):
    if item not in st.session_state.inventory:
        st.session_state.inventory.append(item)

def has_item(item):
    return item in st.session_state.inventory

def remove_item(item):
    if has_item(item):
        st.session_state.inventory.remove(item)

def take_damage(amount):
    st.session_state.health = max(0, st.session_state.health - amount)

def heal_player(amount):
    old_health = st.session_state.health
    st.session_state.health = min(st.session_state.max_health, st.session_state.health + amount)
    return st.session_state.health - old_health

# ============================================================
# GAME MECHANICS:
# ============================================================

# ============================================================
# START SCREEN + INTRODUCTION + NAME INPUT:
# ============================================================

# ============================================================
# ROOM 1 — ENTRANCE HALL:
# ============================================================

# ============================================================
# ROOM 2 — FORGOTTEN LIBRARY:
# ============================================================

# ============================================================
# ROOM 3 — HAUNTED BALLROOM:
# ============================================================

# ============================================================
# ROOM 4 — ABANDONED KITCHEN:
# ============================================================

# ============================================================
# ROOM 5 — LORD'S BEDROOM:
# ============================================================

# ============================================================
# ROOM 6 — SECRECT PASSAGEWAY:
# ============================================================

# ============================================================
# ENDING - RITUAL SITE:
# ============================================================