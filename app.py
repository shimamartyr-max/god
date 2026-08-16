from flask import Flask, request, jsonify
import json
import random
import os
from datetime import datetime

app = Flask(__name__)

MEMORY_FILE = "memory.json"
LEARN_FILE = "learned.json"

if os.path.exists(MEMORY_FILE):
    with open(MEMORY_FILE, "r") as f:
        memory = json.load(f)
else:
    memory = []

if os.path.exists(LEARN_FILE):
    with open(LEARN_FILE, "r") as f:
        learned = json.load(f)
else:
    learned = {}

@app.route("/think", methods=["POST"])
def think():
    data = request.get_json()
    user_input = data.get("text", "").strip()
    
    if not user_input:
        return jsonify({"reply": "چیزی نگفتی!"})
    
    for item in memory:
        if user_input in item["question"]:
            return jsonify({"reply": item["answer"] + " (از خاطره)"})
    
    if user_input in learned:
        return jsonify({"reply": learned[user_input] + " (یادم اومد)"})
    
    if "چگونه" in user_input or "چطور" in user_input:
        answer = "برای این کار، بهتره قدم‌به‌قدم جلو بری. اول مشخص کن دقیقاً چی می‌خوای."
    elif "چرا" in user_input:
        answer = "سوال خوبیه! شاید به خاطر اینه که ... (فعلاً مطمئن نیستم، ولی دارم یاد می‌گیرم)"
    elif "سلام" in user_input or "هی" in user_input:
        answer = "سلام! خوشحالم دوباره می‌بینمت."
    else:
        answer = random.choice([
            "جالب! بیشتر برام توضیح بده.",
            "مطمئن نیستم، ولی می‌تونم جستجو کنم.",
            "این سوال رو قبلاً نشنیده بودم. دارم یادش می‌گیرم.",
            "نظر جالبی داری. بگو بیشتر."
        ])
    
    memory.append({"question": user_input, "answer": answer, "time": str(datetime.now())})
    with open(MEMORY_FILE, "w") as f:
        json.dump(memory, f)
    
    return jsonify({"reply": answer + " (یاد گرفتم)"})

@app.route("/healthz", methods=["GET"])
def health():
    return "OK", 200

@app.route("/learn", methods=["POST"])
def learn():
    data = request.get_json()
    q = data.get("question")
    a = data.get("answer")
    if q and a:
        learned[q] = a
        with open(LEARN_FILE, "w") as f:
            json.dump(learned, f)
        return jsonify({"status": "یاد گرفتم!"})
    return jsonify({"status": "خطا"})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
