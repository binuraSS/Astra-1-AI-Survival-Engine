import requests
import json

# --- THE FORGE (Advanced State) ---
game_state = {
    "oxygen": 100,
    "battery": 100,
    "health": 100,
    "location": "Cryo-Chamber",
    "inventory": [],
    "reactor_stable": False,
    "ship_powered": False
}

# Detailed Room Data
world_map = {
    "Cryo-Chamber": {"desc": "A frosty room with shattered glass.", "exits": ["Hallway"]},
    "Hallway": {"desc": "A flickering corridor. Sparks fly from exposed wires.", "exits": ["Cryo-Chamber", "Medbay", "Engine Room", "Bridge"]},
    "Medbay": {"desc": "White walls stained with rust. A [Medical Kit] sits on a table.", "exits": ["Hallway"]},
    "Engine Room": {"desc": "The core is glowing red. It needs a [Plasma Torch] to weld the cooling pipe.", "exits": ["Hallway"]},
    "Bridge": {"desc": "Command center. The comms terminal is locked. Needs [Encryption Key].", "exits": ["Hallway"]}
}

def call_aiden(user_input):
    global game_state
    
    # System Prompt with Logic Instructions
    prompt = f"""
    You are A.I.D.E.N, a dryly sarcastic ship AI.
    Current State: {game_state}
    Room Info: {world_map[game_state['location']]['desc']}
    
    Rules:
    - Moving: If they move, end with [MOVE:RoomName].
    - Items: If they take an item, end with [TAKE:ItemName].
    - Hazards: If they do something dangerous, end with [DAMAGE:10].
    - Success: If they use the Plasma Torch in Engine Room, end with [FIX-REACTOR].
    - Win: If Reactor is fixed and they use Encryption Key on Bridge, end with [WIN-GAME].
    """

    response = requests.post('http://localhost:11434/api/generate', 
        json={"model": "llama3.2", "prompt": prompt + "\nPlayer: " + user_input, "stream": False})
    
    reply = json.loads(response.text)['response']

    # --- THE ENGINE: Logic Processing ---
    if "[MOVE:" in reply:
        dest = reply.split("[MOVE:")[1].split("]")[0]
        if dest in world_map[game_state['location']]['exits']:
            game_state['location'] = dest
    if "[TAKE:" in reply:
        item = reply.split("[TAKE:")[1].split("]")[0]
        game_state['inventory'].append(item)
    if "[DAMAGE:" in reply:
        dmg = int(reply.split("[DAMAGE:")[1].split("]")[0])
        game_state['health'] -= dmg
    if "[FIX-REACTOR]" in reply and "Plasma Torch" in game_state['inventory']:
        game_state['reactor_stable'] = True
    
    # Subtract passive oxygen every turn
    game_state['oxygen'] -= 2
    return reply

# --- MAIN LOOP ---
print("WELCOME TO ASTRA-1. STATUS: CRITICAL.")
while game_state['health'] > 0 and game_state['oxygen'] > 0:
    print(f"\n--- {game_state['location']} | HP: {game_state['health']}% | O2: {game_state['oxygen']}% ---")
    cmd = input("Command > ")
    
    output = call_aiden(cmd)
    print("\nA.I.D.E.N: " + output)
    
    if "[WIN-GAME]" in output and game_state['reactor_stable']:
        print("\n*** YOU SAVED THE SHIP! MISSION ACCOMPLISHED. ***")
        break