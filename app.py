from flask import Flask, render_template, request, jsonify
from utils.github_analyzer import analyze_profile

app = Flask(__name__)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/analyze", methods=["POST"])
def analyze():
    username = request.form.get("username", "").strip()
    if not username:
        return render_template("index.html", error="Please enter a GitHub username.")
    
    result = analyze_profile(username)
    
    if "error" in result:
        return render_template("index.html", error=result["error"])
    
    return render_template("result.html", data=result)

if __name__ == "__main__":
    app.run(debug=True)
