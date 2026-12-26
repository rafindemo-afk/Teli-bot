from flask import Flask, request, jsonify
import subprocess

app = Flask(__name__)

@app.route("/like", methods=["GET"])
def like_endpoint():
    uid = request.args.get("uid")
    region = request.args.get("region", "bd")

    if not uid:
        return jsonify({"status": "error", "message": "Missing uid"}), 400

    # If like.py takes command-line arguments (e.g., python like.py <uid> <region>)
    result = subprocess.run(
        ["python", "like.py", uid, region],
        capture_output=True,
        text=True
    )

    return jsonify({
        "status": 1 if result.returncode == 0 else 0,
        "output": result.stdout.strip(),
        "error": result.stderr.strip()
    })

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
