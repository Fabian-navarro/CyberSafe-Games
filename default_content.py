"""Built-in fallback copies of the project TOML game configurations.

Used automatically by ``utils.load_toml`` whenever an external .toml file is
missing, unreadable, or malformed so the game always remains playable — both
from source and as a standalone executable launched without external .toml files.
"""

DEFAULT_TOML_CONTENT = {
    'chat_game.toml': '''# Chat Game Dialogue Configuration
# This file contains the dialogue nodes for the Chat Game.

[[conversations]]
friend_message = "Hey! I just got a weird message from 'Admin' asking for my password. Should I give it?"
responses = [
    "Yeah, it's probably for a security update.",
    "No! Real admins will never ask for your password.",
    "I don't know, maybe ask your parents?"
]
correct_response_id = 1
explanation = "Real system admins will never ask for your password via direct message."
spanish_tip = "¡Nunca des tu contraseña! Los administradores reales nunca te la pedirán por chat."

[[conversations]]
friend_message = "Good call. Now someone named 'LuckyWinner' sent me a link saying I won a free iPhone. Should I click it?"
responses = [
    "Sounds too good to be true, better ignore it.",
    "Go for it! Maybe you actually won!",
    "Click it but don't enter any info."
]
correct_response_id = 0
explanation = "Unsolicited prize links are common phishing scams trying to steal your account or install malware."
spanish_tip = "Los enlaces de premios falsos intentan robarte tus datos o instalar virus."

[[conversations]]
friend_message = "Someone in the game lobby is asking for my real name and which school I go to. Is it okay to tell them?"
responses = [
    "Only if they seem nice.",
    "Never share personal info with strangers online!",
    "Just give them a fake name."
]
correct_response_id = 1
explanation = "Personal details like your full name and school can be used by online strangers to track you."
spanish_tip = "Nunca compartas tu nombre real, escuela o dirección con desconocidos en juegos."

[[conversations]]
friend_message = "What about sharing a photo of myself? They said it's just for their friend list."
responses = [
    "Be careful, once a photo is online, you can't take it back.",
    "Sure, photos are harmless.",
    "Only if it's a cool photo!"
]
correct_response_id = 0
explanation = "Photos shared online can be saved, copied, or reshared by anyone without your permission."
spanish_tip = "Las fotos que subes a internet pueden ser descargadas y compartidas por cualquiera."

[[conversations]]
friend_message = "You're right. I should be more careful. Thanks for the help!"
responses = [
    "No problem, stay safe!",
    "Anytime, let's play some games now.",
    "Be careful with those links!"
]
correct_response_id = 0
explanation = "Always encourage friends to practice cyber safety habits online!"
spanish_tip = "¡Excelente! Siempre apoya a tus amigos a navegar de forma segura."
''',
    'connections_game.toml': '''# Connections Game Configuration
# Each category must have exactly 3 items and an educational insight sentence.

[[categories]]
name = "Passwords"
items = ["Strong", "Secret", "Unique"]
insight = "Passwords: Strong, Secret, Unique — Always use numbers, symbols, and keep them secret!"

[[categories]]
name = "Personal Info"
items = ["Address", "Phone", "Birthday"]
insight = "Personal Info: Address, Phone, Birthday — Never share private details with strangers online."

[[categories]]
name = "Safety Actions"
items = ["Block", "Report", "Ask"]
insight = "Safety Actions: Block, Report, Ask — Block mean users and report suspicious activity to adults."

[[categories]]
name = "Safe Places"
items = ["School", "Home", "Library"]
insight = "Safe Places: School, Home, Library — Use trusted Wi-Fi networks in safe environments."

[[categories]]
name = "Trusted People"
items = ["Parents", "Teachers", "Police"]
insight = "Trusted People: Parents, Teachers, Police — Always turn to trusted adults when facing online issues."

[[categories]]
name = "Web Threats"
items = ["Virus", "Scam", "Bully"]
insight = "Web Threats: Virus, Scam, Bully — Recognize digital dangers and avoid unknown downloads."

[[categories]]
name = "Safe Habits"
items = ["Logout", "Update", "Backup"]
insight = "Safe Habits: Logout, Update, Backup — Log out of public devices and keep software updated."
''',
    'sort_game.toml': '''# Sort Game Configuration
# 'is_good' true means it's a good safety practice.

[[sentences]]
text = "Using a strong password with symbols"
is_good = true
explanation = "Complex passwords with symbols prevent unauthorized access to your account."

[[sentences]]
text = "Sharing your password with your best friend"
is_good = false
explanation = "Even best friends shouldn't know your passwords to keep accounts fully secure."

[[sentences]]
text = "Blocking someone who is being mean"
is_good = true
explanation = "Blocking cyberbullies stops unwanted interaction and protects your peace of mind."

[[sentences]]
text = "Clicking on a pop-up that says you won a prize"
is_good = false
explanation = "Prize pop-ups often lead to phishing sites or malware downloads."

[[sentences]]
text = "Asking parents before downloading a new game"
is_good = true
explanation = "Parents can verify whether a downloadable app or game is safe and free of malware."

[[sentences]]
text = "Giving your home address to an online stranger"
is_good = false
explanation = "Sharing your physical address with strangers creates dangerous real-world safety risks."

[[sentences]]
text = "Checking that a website is secure before entering info"
is_good = true
explanation = "Secure websites (HTTPS) encrypt your sensitive information during transmission."
''',
}
