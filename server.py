import os
import subprocess
from flask import Flask, request, jsonify, render_template_string

app = Flask(__name__)

HTML_PAGE = """
<!DOCTYPE html>
<html>
<head>
    <title>FF Like API Panel</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        body { font-family: Arial, sans-serif; background: #121212; color: #fff; text-align: center; padding: 40px; }
        .box { background: #1e1e1e; padding: 25px; border-radius: 10px; max-width: 400px; margin: auto; }
        input, select, button { width: 90%; padding: 12px; margin: 10px 0; border-radius: 6px; border: none; }
        button { background: #ff9800; color: #000; font-weight: bold; cursor: pointer; }
    </style>
</head>
<body>
    <div class="box">
        <h2>FF Like API (Termux)</h2>
        <form action="/like" method="get">
            <input type="text" name="uid" placeholder="Enter Player UID" required>
            <select name="region">
                <option value="bd">BD</option>
                <option value="ind">IND</option>
                <option value="sg">SG</option>
            </select>
            <button type="submit">Send Likes</button>
        </form>
        <p style="font-size: 12px; color: #aaa;">API Endpoint: <code>http://127.0.0</code></p>
    </div>
</body>
</html>
"""

@app.route("/")
def home():
    return render_template_string(HTML_PAGE)

@app.route("/like", methods=["GET"])
def run_like():
    uid = request.args.get("uid")
    region = request.args.get("region", "bd").lower()

    if not uid or not uid.isdigit():
        return jsonify({"status": 0, "error": "Invalid UID"}), 400

    try:
        process = subprocess.run(
            ["python", "Like.py"],
            input=f"{uid}\n",
            capture_output=True,
            text=True,
            timeout=30
        )

        if process.returncode == 0:
            return jsonify({
                "status": 1,
                "uid": uid,
                "region": region,
                "output": process.stdout.strip()
            })
        else:
            return jsonify({
                "status": 0,
                "error": process.stderr.strip() or process.stdout.strip()
            }), 500

    except Exception as e:
        return jsonify({"status": 0, "error": str(e)}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
