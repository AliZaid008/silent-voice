import cv2
import threading
import time
import mediapipe as mp
import math
import platform
import shutil
import subprocess
from collections import Counter

# Speech: the built-in voice of each system (Windows, macOS, or espeak on Linux)
def speak(text):
    safe_text = text.replace("'", "").replace('"', "")
    system = platform.system()
    if system == "Windows":
        cmd = ["PowerShell", "-Command",
               "Add-Type -AssemblyName System.Speech; "
               f"(New-Object System.Speech.Synthesis.SpeechSynthesizer).Speak('{safe_text}');"]
    elif system == "Darwin":
        cmd = ["say", safe_text]
    elif shutil.which("espeak"):
        cmd = ["espeak", safe_text]
    else:
        print("Speech:", safe_text)
        return
    subprocess.run(cmd, check=False)

def get_distance(p1, p2):
    return math.hypot(p1[1] - p2[1], p1[2] - p2[2])

# MediaPipe Setup
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.75, min_tracking_confidence=0.75)
mp_draw = mp.solutions.drawing_utils

cap = cv2.VideoCapture(0)

last_time = 0
gesture_sequence = []
final_sentence = "Start chatting..."
gesture_buffer = []

phrases_dict = {
    ("Open", "Open"): "I am completely open to that.",
    ("Open", "Fist"): "Goodbye, have a great day!",
    ("Open", "Index"): "Hello my friend, how are you?",
    ("Open", "Two"): "It is really nice to meet you.",
    ("Open", "Three"): "Where are we going today?",
    ("Open", "Four"): "Let's bring everyone together.",
    ("Open", "Pinky"): "Thank you so much!",
    ("Open", "Rock"): "Congratulations!",
    ("Open", "Thumb"): "That is a great job.",
    ("Open", "Call"): "Please call me later.",
    ("Open", "Gun"): "I need to point something out.",
    ("Fist", "Open"): "Please wait a moment, I am thinking.",
    ("Fist", "Fist"): "System cleared.",
    ("Fist", "Index"): "I need some help right now.",
    ("Fist", "Two"): "I am feeling very stressed.",
    ("Fist", "Three"): "Could you repeat that?",
    ("Fist", "Four"): "Stop what you are doing.",
    ("Fist", "Pinky"): "I am sorry, my mistake.",
    ("Fist", "Rock"): "Be careful, that is dangerous.",
    ("Fist", "Thumb"): "I will hold on to this.",
    ("Fist", "Call"): "Emergency, I need assistance.",
    ("Fist", "Gun"): "Do not do that again.",
    ("Index", "Open"): "I am doing great, thank you.",
    ("Index", "Fist"): "I did not catch that.",
    ("Index", "Index"): "I have a very important point.",
    ("Index", "Two"): "That sounds like a good idea.",
    ("Index", "Three"): "I have a quick question.",
    ("Index", "Four"): "Let me count the ways.",
    ("Index", "Pinky"): "Excuse me for a second.",
    ("Index", "Rock"): "I am so excited!",
    ("Index", "Thumb"): "I agree with your point.",
    ("Index", "Call"): "Who was that on the phone?",
    ("Index", "Gun"): "Look exactly right there.",
    ("Two", "Open"): "Yes, I completely agree.",
    ("Two", "Fist"): "Let us take a short break.",
    ("Two", "Index"): "What are we going to do now?",
    ("Two", "Two"): "We are in this together.",
    ("Two", "Three"): "Let's work as a team.",
    ("Two", "Four"): "There are too many options.",
    ("Two", "Pinky"): "I am sorry about the mix up.",
    ("Two", "Rock"): "See you tomorrow.",
    ("Two", "Thumb"): "Two thumbs up from me.",
    ("Two", "Call"): "Let's do a group call.",
    ("Two", "Gun"): "We need to choose one direction.",
    ("Three", "Open"): "That is fantastic news!",
    ("Three", "Fist"): "I do not understand at all.",
    ("Three", "Index"): "Look at this over here.",
    ("Three", "Two"): "Give me a few minutes.",
    ("Three", "Three"): "Third time is the charm.",
    ("Three", "Four"): "We are almost finished.",
    ("Three", "Pinky"): "No problem at all.",
    ("Three", "Rock"): "Have a safe trip.",
    ("Three", "Thumb"): "I highly recommend this.",
    ("Three", "Call"): "Conference call in five minutes.",
    ("Three", "Gun"): "Let's move to the next item.",
    ("Four", "Open"): "Everything is perfectly fine.",
    ("Four", "Fist"): "Close the door, please.",
    ("Four", "Index"): "First of all, listen to me.",
    ("Four", "Two"): "I have a couple of thoughts.",
    ("Four", "Three"): "Just a few more things.",
    ("Four", "Four"): "Keep it absolutely square.",
    ("Four", "Pinky"): "I promise I will do it.",
    ("Four", "Rock"): "This is a solid plan.",
    ("Four", "Thumb"): "Everything is under control.",
    ("Four", "Call"): "I will notify everyone.",
    ("Four", "Gun"): "Take a look at the details.",
    ("Pinky", "Open"): "I need to use the restroom.",
    ("Pinky", "Fist"): "I am feeling very tired.",
    ("Pinky", "Index"): "I am thirsty, I need water.",
    ("Pinky", "Two"): "I am hungry, let's eat.",
    ("Pinky", "Three"): "What time is it right now?",
    ("Pinky", "Four"): "I need some personal space.",
    ("Pinky", "Pinky"): "Little by little we get there.",
    ("Pinky", "Rock"): "That is a tiny detail.",
    ("Pinky", "Thumb"): "Just a little bit better.",
    ("Pinky", "Call"): "I will call you specifically.",
    ("Pinky", "Gun"): "That is exactly the small issue.",
    ("Rock", "Open"): "This is awesome!",
    ("Rock", "Fist"): "Stop doing that right now.",
    ("Rock", "Index"): "Turn up the volume.",
    ("Rock", "Two"): "Turn down the volume.",
    ("Rock", "Three"): "Play some music.",
    ("Rock", "Four"): "Change the song.",
    ("Rock", "Pinky"): "That is totally wild.",
    ("Rock", "Rock"): "Keep rocking on.",
    ("Rock", "Thumb"): "I am feeling very confident.",
    ("Rock", "Call"): "Let's throw a party.",
    ("Rock", "Gun"): "Let's hit the road.",
    ("Thumb", "Open"): "Good morning everyone.",
    ("Thumb", "Fist"): "I strongly disagree.",
    ("Thumb", "Index"): "I have one positive thought.",
    ("Thumb", "Two"): "That is twice as good.",
    ("Thumb", "Three"): "Excellent work.",
    ("Thumb", "Four"): "Four stars out of five.",
    ("Thumb", "Pinky"): "It is okay, don't worry.",
    ("Thumb", "Rock"): "You absolutely nailed it.",
    ("Thumb", "Thumb"): "Perfect, I love it.",
    ("Thumb", "Call"): "Sounds like a plan, call me.",
    ("Thumb", "Gun"): "You are right on target.",
    ("Call", "Open"): "Let's open communication.",
    ("Call", "Fist"): "Hang up the phone.",
    ("Call", "Index"): "I am waiting for a message.",
    ("Call", "Two"): "Send me a text instead.",
    ("Call", "Three"): "Check your email.",
    ("Call", "Four"): "Broadcast the message to the team.",
    ("Call", "Pinky"): "Just a quick chat.",
    ("Call", "Rock"): "Loud and clear.",
    ("Call", "Thumb"): "Good talking to you.",
    ("Call", "Call"): "Stay in touch.",
    ("Call", "Gun"): "Shoot me an email.",
    ("Gun", "Open"): "Expand on that idea.",
    ("Gun", "Fist"): "Target locked, let's go.",
    ("Gun", "Index"): "That is exactly the point.",
    ("Gun", "Two"): "Aim for the middle.",
    ("Gun", "Three"): "Triangulate the problem.",
    ("Gun", "Four"): "Look at the big picture.",
    ("Gun", "Pinky"): "Focus on the small stuff.",
    ("Gun", "Rock"): "We hit a roadblock.",
    ("Gun", "Thumb"): "Nailed the objective.",
    ("Gun", "Call"): "Direct line, no waiting.",
    ("Gun", "Gun"): "Right on the money.",
}

def detect_gesture(lmList):
    fingers = []
    
    # Thumb Detection
    thumb_tip_dist = get_distance(lmList[4], lmList[17])
    thumb_joint_dist = get_distance(lmList[3], lmList[17])
    fingers.append(1 if thumb_tip_dist > thumb_joint_dist else 0)

    # 4 Finger Detection
    for tip_id in [8, 12, 16, 20]:
        fingers.append(1 if lmList[tip_id][2] < lmList[tip_id - 2][2] else 0)

    # Combinations
    if fingers in [[1, 1, 1, 1, 1], [0, 1, 1, 1, 1]]: return "Open"
    if fingers == [0, 0, 0, 0, 0]: return "Fist"
    if fingers == [0, 1, 0, 0, 0]: return "Index"
    if fingers == [0, 1, 1, 0, 0]: return "Two"
    if fingers == [0, 1, 1, 1, 0]: return "Three"
    if fingers == [0, 1, 1, 1, 1]: return "Four"
    if fingers == [0, 0, 0, 0, 1]: return "Pinky"
    if fingers == [0, 1, 0, 0, 1]: return "Rock"
    if fingers == [1, 0, 0, 0, 0]: return "Thumb"
    if fingers == [1, 0, 0, 1, 1]: return "Call"
    if fingers == [1, 1, 0, 0, 0]: return "Gun"

    return None

while True:
    success, img = cap.read()
    if not success:
        break

    img = cv2.flip(img, 1)
    h, w, _ = img.shape
    results = hands.process(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))

    current_gesture = None
    if results.multi_hand_landmarks:
        for handLms in results.multi_hand_landmarks:
            mp_draw.draw_landmarks(img, handLms, mp_hands.HAND_CONNECTIONS)
            lmList = [[id, int(lm.x * w), int(lm.y * h)] for id, lm in enumerate(handLms.landmark)]

            if lmList:
                detected = detect_gesture(lmList)
                if detected:
                    gesture_buffer.append(detected)
                    if len(gesture_buffer) > 8:
                        gesture_buffer.pop(0)

                    current_gesture = Counter(gesture_buffer).most_common(1)[0][0]

                current_time = time.time()
                if current_gesture and (current_time - last_time) > 2:
                    if len(gesture_sequence) == 0 or gesture_sequence[-1] != current_gesture:
                        gesture_sequence.append(current_gesture)
                        last_time = current_time

                        if len(gesture_sequence) == 2:
                            combo = tuple(gesture_sequence)
                            if combo in phrases_dict:
                                final_sentence = phrases_dict[combo]
                                threading.Thread(target=speak, args=(final_sentence,), daemon=True).start()
                            gesture_sequence = []

    # Rendering Overlay
    cv2.putText(img, f'Combo: {" + ".join(gesture_sequence)}', (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 3)
    cv2.rectangle(img, (0, h - 80), (w, h), (0, 0, 0), cv2.FILLED)
    cv2.putText(img, final_sentence, (20, h - 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

    cv2.imshow("SilentVoice", img)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
