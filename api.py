import os
from flask import Flask, request, jsonify
# Import the main function from your like.py file
# (Adjust 'send_like' to match the function name inside your like.py)
import like 

app = Flask(__name__)

@app.route("/")
def home():
    return jsonify({"status": "online", "message": "FF Like API is running"})

@app.route("/like", methods=["GET"])
def handle_like():
    uid = request.args.get("uid")
    region = request.args.get("region", "bd").lower()

    if not uid:
        return jsonify({"status": 0, "error": "Missing uid parameter"}), 400

    try:
        # Call your like.py logic here and return its result
        result = like.main(uid, region)  # Update this line to match like.py
        return jsonify({"status": 1, "uid": uid, "region": region, "result": result})
    except Exception as e:
        return jsonify({"status": 0, "error": str(e)}), 500

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port)
