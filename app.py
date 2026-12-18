import os
import streamlit as st
import random
from dotenv import load_dotenv
from google import genai

if load_dotenv is not None:
    load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=api_key) if api_key is not None else None
# ============================================================
# PAGE SETUP AND GAME SETUP
# ============================================================

st.set_page_config(page_title="A Soul for the Taking", page_icon= "🕯️", layout="centered")
st.markdown(
    """
    <style>
    .stButton > button {
        background-color: #8B2635;
        color: #F0E8DD;
        border: 1px solid #B76E79;
        border-radius: 8px;
        font-family: Georgia, serif;
        font-size: 16px;
        font-weight: bold;
        padding: 10px 20px;
    }
    .stButton > button:hover {
        background-color: #5C1725;
        color: #FFFFFF;
        border: 1px solid #D6A0A8;
    }
    
    h1, h2, h3, p, label,
    .stMarkdown,
    .stTextInput input {
        font-family: Georgia, serif;}

    body, p, label, li,
    .stMarkdown,
    .stText,
    .stCaption {
        color: #E8DCC8;
    }

    h1, h2, h3 {
        color: #C9A46A;}
    </style>
    """,
    unsafe_allow_html=True,
)

if "game_started" not in st.session_state:
    st.session_state.game_started = False

def start_game(name):
    st.session_state.game_started = True
    st.session_state.player_name = name
    st.session_state.health = 20
    st.session_state.max_health = 20
    st.session_state.inventory = []
    st.session_state.rooms = ["Entrance Hall", "Forgotten Library", "Haunted Ballroom", "Abandoned Kitchen", "Lord's Bedroom", "Secret Passageway", "Ritual Chamber"]
    st.session_state.room_number = 0
    st.session_state.result_type = ""
    st.session_state.result_message = ""
    st.session_state.result_value = ""
    st.session_state.action_complete = False
    st.session_state.ghost_defeated = False
    st.session_state.combat_started = False
    st.session_state.bedroom_panel_found = False
    st.session_state.bedroom_panel_open = False
    st.session_state.ritual_ending = None
    st.session_state.ritual_story = ""

def restart_game():
    st.session_state.clear()
    st.rerun()

def move_on():
    st.session_state.room_number += 1
    st.session_state.action_complete = False
    st.session_state.result_type = ""
    st.session_state.result_message = ""
    st.session_state.result_value = ""
    st.rerun()


def current_room():
    return st.session_state.rooms[st.session_state.room_number]

def generate_story(room, action, outcome, fallback):
    if client is None:
        return fallback
    inventory_text = ", ".join(st.session_state.inventory)
    prompt = f""""Write in the voice of a dark, brooding gothic narrator. Use rich, visceral, and atmospheric prose filled with shadows, decay, and dread. Maintain a relentless, intense tone—as if recounting a doomed confession from a candlelit crypt. Favor dramatic pacing, haunting metaphors, and an ominous sense of inevitability. Avoid modern slang, humor, or lightheartedness."
    Player: {st.session_state.player_name}
    Room: {room}
    Health: {st.session_state.health} / {st.session_state.max_health}
    Inventory: {inventory_text}
    Action: {action}
    Outcome: {outcome}
    Describe what happens in 40 to 60 words.
    Use second person.
    Do not change the outcome.
    Do not change health or inventory.
    Do not introduce new choices.
    Do not use players name."""

    try:
        with st.spinner("The manor is writing your story... Please wait."):
            interaction = client.interactions.create(
                model="gemini-3.5-flash-lite",
                input=prompt,
                generation_config={"thinking_level": "minimal"})
        if interaction.output_text:
            return interaction.output_text
        return fallback
    except Exception as error:
        st.error(f"Gemini Error: {error}")
        return fallback
        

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
        st.progress(st.session_state.health / st.session_state.max_health, text=f"Health: {st.session_state.health}/{st.session_state.max_health}",)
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
        st.write(message)
    elif result == "banished":
        st.success("The ghost is banished!")
        st.write(message)
    elif result == "escaped":
        st.warning("You escape the ballroom.")
        st.write(message)
    elif result == "heal":
        st.success(f"✚ HEALED: you recover {value} HP")
        st.write(message)
    else:
        st.info(message)

def show_move_on_button(text ="Move On"):
    if st.button(text, width="stretch"):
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
def roll_dice(maxNumber):
    return random.randint(1, maxNumber)

def attack_ghost():
    st.session_state.combat_started = True
    roll = roll_dice(20)
    damage = 0
    if roll >= 15:
        st.session_state.ghost_defeated = True
        outcome = "The Player somehow manages to drive the ghost away"
    elif roll >= 7:
        damage = 3
        outcome = "The player charges forward the ghost just wants you to run so he gives you a small hit hoping it was change your mind"
    elif roll >= 2:
        damage = 5
        outcome = "The player is scared to move making the ghost more irritated and decide to attack the player more intensely"
    else:
        damage = 8
        outcome = "The player seems to notice the ghost is full of rage"

    if damage:
        take_damage(damage)
    story = generate_story("The Haunted Ballroom", "You take on Lord Blackwood", outcome, outcome)
    if damage:
        set_results("damage", story, damage)
    else:
        set_results("banished", story)

def use_potion():
    potion_name = "Health Potion"
    if has_item(potion_name) and st.session_state.health < st.session_state.max_health:
        if st.button("Use Health Potion", width="stretch"):
            recovered = heal_player(10)
            remove_item(potion_name)
            set_results("heal", f"You drink the potion and recover {recovered} HP.", recovered)

# ============================================================
# START SCREEN + INTRODUCTION + NAME INPUT:
# ============================================================
if not st.session_state.game_started:
    st.title("👻 A SOUL FOR THE TAKING! 👻")
    st.subheader("ONE INVITATION. ONE TERRIBLE FATE.")
    st.image("images/manor.jpg", use_container_width=400)

    st.divider()
    
    st.write("You receive a mysterious invitation from Lord Blackwood, asking for help to investigate the strange occourances happening at his mansion. " \
    "He promises a generous reward for your assistance.")
    st.subheader("Welcome stranger. . To Blackwood manor.")
    entered_name = st.text_input("Please tell me your name?")
    if st.button("Enter the Manor", width="stretch"):
        if entered_name.strip():
            start_game(entered_name.strip())
            st.rerun()
        else:
            st.warning("Please enter your name first!")

else:
    show_player_info()
    room = current_room()

    if st.session_state.health <= 0:
        show_room("💀 Game Over", "Your strength fades, your knees buckle, and the darkness begins to consume you. The manor has claimed yet another soul.")
        st.error("You failed to overcome the darkness of the manor")
        if st.button("Restart", width="stretch"):
            restart_game()
        st.stop()

# ============================================================
# ROOM 1 — ENTRANCE HALL:
# ============================================================
    if room == "Entrance Hall":
        st.image("images/entrance.jpg", use_container_width=400)
        show_room("The Entrance Hall", "You walk inside. The heavy front doors slam shut behind you. Dust covers the furniture, and cobwebs hang from the ceiling. You notice a large portrait a head of you.")
        
        st.title("CASE FILE 001")
        st.subheader("ENTRANCE HALL")
        st.write("BLACKWOOD MANOR | THE ENTRANCE")

        if not st.session_state.action_complete:

            st.subheader("INVESTIGATION LOG")
            st.write("01 - THE FRONT DOOR")
            if st.button("Try the front door", width="stretch"):
                outcome = "The player trys the big heavvy front doors but it seems to be tightly locked"
                story = generate_story("The Entrance Hall", "You jump at the sound of the door and turn around", outcome, "You push and pull with all your might but the doors wont open, you are trapped..")
                st.warning(story)

            st.write("02 - LOOKING AROUND THE ENTRANCE HALL")
            if st.button("Search the Entrance", width="stretch"):
                outcome = "The Player looks around the entrance hall, checking old papers scattered on a desk nearby they find a torn note that reads 'What is promised cannot always be undone. the price must be paid' and finds a small brass key"
                story = generate_story("The Entrance Hall", "You innvestigate the entrance hall", outcome, "You see a torn note with a small brass key underneath.")
                add_item("Small Brass Key")
                set_results("item", story, "Small Brass Key")

            st.write("03 - THE PORTRAIT")
            if st.button("Inspect the portrait", width="stretch"):
                outcome = "The player walks through a run down entrance hall, they come across a large portrait of lord blackwood they find nothing unsual"
                story = generate_story("The Entrance Hall", "You continue through the hallway", outcome, "You see nothing unsual and decides to leave.")
                set_results("success", story)
                st.rerun()
        if st.session_state.action_complete:
            show_results()
            show_move_on_button()
    
# ============================================================
# ROOM 2 — FORGOTTEN LIBRARY:
# ============================================================
    if room == "Forgotten Library":

        st.title("ARCHIVE 002")
        st.write("THE FORGOTTEN LIBRARY")
        st.write("BLACKWOOD MANOR | RESTRICTED ARCHIVE")
        st.image("images/library.jpg", use_container_width=400)
        
        show_room("The Forgotten Library", "You leave the entrance hall and make your way into the forgotten library. Towering bookshelves line the walls, covered in dust and cobwebs. Old books and papers are scattered across the floor. It looks as though nobody has entered this room for years.")

        if not st.session_state.action_complete:
            st.subheader("RESEARCH ACTIVITIES")

            st.write("01 - BOOKSHELF RESEARCH")
            if st.button("Search the bookshelves", width="stretch"):
                outcome = "The player discovers old books on supernatural creatures, eternal life and the price that must be paid"
                story = generate_story("The Forgotten Library", "You walk over to some old bookshelves", outcome, "Your suprised at what you find")
                st.warning(story)
            st.divider()

            st.write("02 - WRITING DESK")
            if st.button("Examine the Desk", width="stretch"):
                outcome = "The player discovers letters revealing Lord Blackwood's obsession with eternal life."
                story = generate_story("The Forgotten Library", "You see a desk littered with old letters", outcome, "You get a strange feeling about the lord after readinng them")
                st.warning(story)
            st.divider()

            st.write("03 - SCATTERED PAPERS")
            if st.button("Seacrh the Papers", width="stretch"):
                outcome = "The player searches the scattered papers on the floor they discover a piece of paper that reads 'The year the bargain was sealed is the key to what lies hidde. Rememeber the year: 1897"
                story = generate_story("The Forgotten Library", "You crouch down to look through the scattered papers", outcome, "You found a piece of paper with a code on it you put it away for now")
                add_item("Combination code - 1897")
                set_results("item", story, "Combination code - 1897")
                st.rerun()
            st.divider()

        else:
            show_results()
            show_move_on_button()
# ============================================================
# ROOM 3 — HAUNTED BALLROOM:
# ============================================================
    if room == "Haunted Ballroom":
        show_room("The Haunted ballroom", "As you step into the ballroom, a grand piano begins playing by itself. The music is slow and haunting. Suddenly, the music stops. A pale figure appears beside the piano. He's clothes are torn, his face is ghostly and his eyes are filled with fear. He whispers: 'You shouldnd not have come here.. He knows you are here.'' He turns towards you and says 'Leave this place… or die!!'")

        st.title("GHOST REPORT 003")
        st.subheader("THE HAUNTED BALLROOM")
        st.image("images/ballroom.jpg", use_container_width=400)
        
        if not st.session_state.action_complete:
            st.subheader("INCIDENT REPORT")
            st.write("HOSTILE ENTITY: LORD BLACKWOOD")
            if not st.session_state.combat_started:
                st.write("01 - LEAVE THE GHOST")
                if st.button("Leave", width="stretch"):
                    take_damage(3)
                    outcome = "The player escapes the ballroom, but the ghost lands a warning strike as they leave"
                    story = generate_story("The Haunted Ballroom", "You flee from Lord Blackwood", outcome, outcome,)
                    set_results("escaped", story,)
                st.divider()
                
                st.write("02 - ATTACK THE GHOST")
            else:
                st.write("ATTACK THE GHOST")
            if st.button("Attack the Ghost", width="stretch"):
                attack_ghost()
        if st.session_state.action_complete:
            show_results()
            if st.session_state.ghost_defeated or st.session_state.result_type == "escaped":
                show_move_on_button()
            elif st.button("Attack Again"):
                attack_ghost()


# ============================================================
# ROOM 4 — ABANDONED KITCHEN:
# ============================================================
    if room == "Abandoned Kitchen":
        show_room("The Abandoned Kitchen", "You leave the ballroom and stumble into a neglected kitchen with dusty cupboards, rusty pots and pans, an old fireplace and a large wooden table. ")

        st.title("KITCHEN RECORD 004")
        st.subheader("THE ABANDONED KITCHEN")
        st.write("BLACKWOOD MANOR | PROPERTY CONDITION: NEGLECTED")
        st.image("images/kitchen.jpg", use_container_width=400)

        st.subheader("INVESTIGATION RECORDS")
        if not st.session_state.action_complete:

            st.write("01 - THE CUPBOARDS")
            if st.button("Search cupboards", width="stretch"):
                outcome = "The player walks over to the cupboards, nothing but dust and decay, they find nothing useful"
                story = generate_story("The Abandoned Kitchen", "You walk over to the cupoards hoping to find something useful", outcome, "You close the cupboard doors and move on")
                set_results("success", story)
            st.divider()

            st.write("02 - THE FIREPLACE")
            if st.button("Examine the fireplace", width="stretch"):
                outcome = "The player examines the fireplace but sees nothing but ash and burnt parchments, someone clearly wanted to get rid of it"
                story = generate_story("The Abandoned Kitchen", "You decide to take a look at the fireplace", outcome, "You find nothing and decide to move on")
                set_results("success", story)
            st.divider()

            st.write("03 - THE TABLE")
            if st.button("Examine the table", width="stretch"):
                found_potion = has_item("Small Brass Key")
                if found_potion:
                    outcome = "The player takes a look at the large wooden table in front of them. resting on the top is a locked wooden box, they open it to find a vial of red liquid. It smells sweet"
                    add_item("Health Potion")
                    remove_item("Small Brass Key")
                else:
                    outcome = "The Player takes a look at the table and comes across a locked wooden box, they have no way to open it."
                story = generate_story("The Abandoned Kitchen", "You decide to take alook at the items on top of the table", outcome, outcome)
                if found_potion:
                    set_results("item", story, "Health Potion")
                else:
                    set_results("success", story)
            st.divider()
        if st.session_state.action_complete:
            show_results()
            show_move_on_button()
        use_potion()

# ============================================================
# ROOM 5 — LORD'S BEDROOM:
# ============================================================
    if room == "Lord's Bedroom":
        show_room("The Lord's Bedroom", "You enter a large, gloomy bedroom. There's an enormous four-poster bed, an old writing desk, dusty furniture and another portrait of Lord Blackwood.")

        st.title("PERSONAL RECORD 005")
        st.subheader("LORD BLACKWOOD'S BEDROOM")
        st.write("BLACKWOOD MANOR | PRIVATE QUARTERS")
        st.image("images/bedroom.jpg", use_container_width=400)

        st.subheader("PERSONAL INVESTIGATION")

        if not st.session_state.action_complete:
            st.write("THE WRITING DESK")
            if st.button("Seach the desk", width="stretch"):
                outcome = "The player comes across a writing desk littered with old letters containing Lord Blackwoods growing desperation and obsession with eternal life."
                story = generate_story("The Lord's Bedroom", "As you walk through the room you see an old writing desk", outcome, "You finally understand whats happening here.")
                st.warning(story)
            st.divider()

            st.write("02 - THE BED")
            if st.button("Examine the bed", width="stretch"):
                outcome = "The player looks at the bed and finds nothing but ragged sheets and laid out old clothes. Looks like no one has touched them in years"
                story = generate_story("The Lord's Bedroom", "You look over at the bed", outcome, "You find nothing of interest")
                st.warning(story)
            st.divider()

            st.write("03 - THE PORTRAIT")
            if st.button("Examine the portrait", width="stretch"):
                st.session_state.bedroom_panel_found = True
                outcome = "The player notices something unsual about the wall behind the portrait. Taking down the portrait reveals a hidden panel with a four digit code lock "
                story = generate_story("The Lord's Bedroom", "You walk over to the portrait", outcome, "It reveals a secret passageway")
                set_results("success", story)
            st.divider()
        if st.session_state.action_complete:
            show_results()

        if st.session_state.get("bedroom_panel_found", False):
            if not st.session_state.get("bedroom_panel_open", False):
                st.subheader("HIDDEN PANEL")
                st.write("Enter the four-digit combination.")
                bedroom_code = st.text_input("Combination", max_chars=4, key="bedroom_code")
                if st.button("Enter", width="stretch"):
                    if bedroom_code == "1897":
                        st.session_state.bedroom_panel_open = True
                        outcome = "The Player correctly puts in the code, they hear a lock click open and a part of the wall starts sliding open."
                        story = generate_story("Hidden Panel", "You put in the combination", outcome, "You step into the mysterious hallway")
                        set_results("success", story)
                    else:
                        st.warning("Password is wrong. Please try agin")
            else:
                st.success("The hidden panel is open.")
                show_move_on_button()
        use_potion()
# ============================================================
# ROOM 6 — SECRECT PASSAGEWAY:
# ============================================================
    if room == "Secret Passageway":

        st.title("PASSAGE RECORD 006")
        st.subheader("THE HIDDEN PASSAGE")
        st.write("BLACKWOOD MANOR | RESTRICTED ACCESS")
        st.image("images/passageway.jpg", use_container_width=400)

        show_room("The Secret Passageway", "You step into the narrow stone passageway. The walls are damp, cobwebs everywhere and strange markings have been carved into the stone")

        st.subheader("RECOVERED INSCRIPTION")
        st.write("'A soul for a soul. A life for eternity.' 'The bargain must be honoured.'")
        st.divider()

        st.subheader("INVESTIGATION CONCLUSION")
        st.write("Lord Blackwood sacrificed a soul in exchange for eternal life. Whoever or whatever he made his bargain with is waiting somewhere beyond this passage.")

        if st.session_state.action_complete:
            show_results()

        use_potion()
        show_move_on_button()

# ============================================================
# ENDING - RITUAL CHAMBER:
# ============================================================
    if room == "Ritual Chamber":
        st.title("FINAL RECORD 007")
        st.subheader("THE RITUAL CHAMBER")
        st.write("BLACKWOOD MANOR | FINAL ENCOUNTER")
        st.image("images/ritual.jpg", use_container_width=400)

        show_room("The Ritual Chamber", "The passageway opens up into a large underground chamber. An ancient alter stands in the middle of the room, surrounded by burning candles and strange symbols etched into the stone floor.")
        
        st.subheader("HOSTILE ENTITY: THE HOLLOWED ONE")
        st.write("A dark shape begins to emerges from the darkness. A tall, twisted, monstrous shadow with unnaturally thin limbs and pale glowing eyes stands before you. It speaks and offers you a deal. 'You cannot escape me. But perhaps we can come to an arrangement. Serve me, and you might just leave this place alive..'")

        if st.session_state.ritual_ending is None:
            st.write("01 - FIGHT THE HOLLOWED ONE")
            if st.button("Fight", width="stretch"):
                roll = random.randint(1, 10)
                if roll >= 6:
                    outcome = "The player turns down the offer and choose to fight after a long and rough battle the player finally manages to defeat The Hollowed One, the creature lets out a terrible screeching scream resulting in the manors walls start to crumble around the player, they manage to get out of there just in time. The nightmare of the manor is finally over."
                    st.session_state.ritual_ending = "Ending 1"
                else:
                    st.session_state.health -= 3
                    outcome = "The player turns down the offer and decides to fight but after multiple strikes and attempts to beat the hollowed in the end it is just too powerful for them to overcome. in the end the hollowed one gives a menacing laugh before taking the players soul, they are now trapped in the manor forever"
                    st.session_state.ritual_ending = "Ending 2"

                story = generate_story("The Ritual Chamber", "You decide to turn down the offer and fight", outcome, outcome)
                st.session_state.ritual_story = story
                st.rerun()

            st.write("02 - ACCEPTING THE DEAL")
            if st.button("Accept", width="stretch"):
                outcome = "The player decides to think about the offer and decides hes life is more important. They think that if they accept they will get to leave the place alive. But the hollowed one has decieved them and makes the player its servent. Destined to do its bidding, send out invitations for other unsuspecting victims the hollowed one can devour"
                story = generate_story("The Ritual Chamber", "You decide to take the creature's offer thinking it will out you to leave", outcome, "In the end The Hollowed One decieves you")
                st.session_state.ritual_story = story
                st.session_state.ritual_ending = "Ending 3"
                st.rerun()

        else:
            if st.session_state.ritual_ending == "Ending 1":
                st.success("Ending 1 - Freedom")
                st.balloons()
            elif st.session_state.ritual_ending == "Ending 2":
                st.error("Ending 2 - Another Lost Soul")
            elif st.session_state.ritual_ending == "Ending 3":
                st.warning("Ending 3 - The New Servent")

            st.write(st.session_state.ritual_story)
            if st.button("RESTART", width="stretch"):
                restart_game()
