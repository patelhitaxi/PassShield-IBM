from flask import Flask, request, render_template_string
import re
import math

app = Flask(__name__)

COMMON_PASSWORDS = [
    "password",
    "123456",
    "12345678",
    "password123",
    "admin",
    "welcome",
    "qwerty",
    "letmein",
    "abc123"
]

HTML = """
<!DOCTYPE html>
<html>
<head>
<title>PassShield - Password Security Audit Tool</title>

<style>

*{
    margin:0;
    padding:0;
    box-sizing:border-box;
    font-family:'Segoe UI',sans-serif;
}

body{
    min-height:100vh;
    display:flex;
    justify-content:center;
    align-items:center;
    padding:20px;

    background:
    linear-gradient(
    135deg,
    #0f172a,
    #1e1b4b,
    #111827
    );

    color:white;
}

.container{
    width:95%;
    max-width:1000px;

    background:rgba(255,255,255,0.05);
    backdrop-filter:blur(15px);

    border:1px solid rgba(255,255,255,0.1);

    border-radius:20px;

    padding:40px;

    box-shadow:0 0 30px rgba(124,58,237,0.4);
}

h1{
    text-align:center;
    margin-bottom:10px;
}

.subtitle{
    text-align:center;
    color:#cbd5e1;
    margin-bottom:30px;
}

input[type=password],
input[type=text]{
    width:100%;
    padding:16px;
    border-radius:12px;
    border:1px solid #334155;
    background:#0f172a;
    color:white;
    font-size:18px;
    outline:none;
}

.checkbox{
    margin-top:12px;
    color:#cbd5e1;
}

button{
    width:100%;
    margin-top:15px;

    padding:16px;

    border:none;
    border-radius:12px;

    color:white;
    font-size:18px;
    font-weight:bold;

    cursor:pointer;

    background:
    linear-gradient(
    90deg,
    #7c3aed,
    #2563eb
    );
}

button:hover{
    transform:translateY(-2px);
}

.card{
    margin-top:25px;
    background:#0f172a;
    border-radius:15px;
    padding:25px;
}

.score{
    font-size:34px;
    font-weight:bold;
}

.bar{
    margin-top:15px;
    height:20px;
    background:#1e293b;
    border-radius:50px;
    overflow:hidden;
}

.fill{
    height:100%;
    transition:0.5s;
}

.grid{
    display:grid;
    grid-template-columns:repeat(auto-fit,minmax(220px,1fr));
    gap:15px;
    margin-top:20px;
}

.box{
    background:#111827;
    padding:15px;
    border-radius:12px;
}

.good{
    color:#22c55e;
}

.bad{
    color:#ef4444;
}

ul{
    margin-top:10px;
    padding-left:20px;
}

li{
    margin-bottom:8px;
}

.footer{
    text-align:center;
    margin-top:25px;
    color:#94a3b8;
}

</style>
</head>

<body>

<div class="container">

<h1>🛡 PassShield</h1>

<p class="subtitle">
Advanced Password Security Audit Tool
</p>

<form method="POST">

<input
type="password"
id="password"
name="password"
placeholder="Enter Password"
required>

<div class="checkbox">
    <input
    type="checkbox"
    onclick="togglePassword()">
    Show Password
</div>

<button type="submit">
Run Security Audit
</button>

</form>

{% if score is not none %}

<div class="card">

<div class="score">
Security Score: {{score}} / 100
</div>

<div class="bar">
<div
class="fill"
style="
width:{{score}}%;
background:{{bar_color}};
">
</div>
</div>

<div class="grid">

<div class="box">
<h3>Risk Level</h3>
<h2 style="color:{{risk_color}}">
{{risk}}
</h2>
</div>

<div class="box">
<h3>Entropy</h3>
<h2>{{entropy}} bits</h2>
</div>

<div class="box">
<h3>Compliance</h3>
<h2 class="{{compliance_class}}">
{{compliance}}
</h2>
</div>

<div class="box">
<h3>Password Length</h3>
<h2>{{password_length}} Characters</h2>
</div>

</div>

<div style="margin-top:25px;">

<h3>Security Recommendations</h3>

<ul>
{% for item in feedback %}
<li>{{item}}</li>
{% endfor %}
</ul>

</div>

</div>

{% endif %}

<div class="footer">
Cybersecurity Project • Password Security Assessment Dashboard
</div>

</div>

<script>
function togglePassword(){

    var x = document.getElementById("password");

    if(x.type === "password"){
        x.type = "text";
    }
    else{
        x.type = "password";
    }
}
</script>

</body>
</html>
"""

@app.route("/", methods=["GET", "POST"])
def home():

    score = None
    entropy = 0
    risk = ""
    compliance = ""
    compliance_class = ""
    password_length = 0

    feedback = []

    bar_color = "#22c55e"
    risk_color = "#22c55e"

    if request.method == "POST":

        password = request.form["password"]

        password_length = len(password)

        score = 0

        if len(password) >= 12:
            score += 20
        else:
            feedback.append("Use at least 12 characters.")

        if re.search(r"[A-Z]", password):
            score += 15
        else:
            feedback.append("Add uppercase letters.")

        if re.search(r"[a-z]", password):
            score += 15
        else:
            feedback.append("Add lowercase letters.")

        if re.search(r"\d", password):
            score += 15
        else:
            feedback.append("Include numbers.")

        if re.search(r"[^A-Za-z0-9]", password):
            score += 15
        else:
            feedback.append("Include special characters.")

        if password.lower() not in COMMON_PASSWORDS:
            score += 20
        else:
            feedback.append(
                "Password found in common password list."
            )

        charset = 0

        if re.search(r"[a-z]", password):
            charset += 26

        if re.search(r"[A-Z]", password):
            charset += 26

        if re.search(r"\d", password):
            charset += 10

        if re.search(r"[^A-Za-z0-9]", password):
            charset += 32

        if charset > 0:
            entropy = round(
                len(password) * math.log2(charset),
                2
            )

        if score < 40:
            risk = "CRITICAL"
            risk_color = "#ef4444"
            bar_color = "#ef4444"

        elif score < 60:
            risk = "HIGH"
            risk_color = "#f97316"
            bar_color = "#f97316"

        elif score < 80:
            risk = "MEDIUM"
            risk_color = "#eab308"
            bar_color = "#eab308"

        else:
            risk = "LOW"
            risk_color = "#22c55e"
            bar_color = "#22c55e"

        if score >= 80:
            compliance = "PASS"
            compliance_class = "good"

            if not feedback:
                feedback.append(
                    "Password meets recommended security standards."
                )
        else:
            compliance = "FAIL"
            compliance_class = "bad"

    return render_template_string(
        HTML,
        score=score,
        entropy=entropy,
        risk=risk,
        compliance=compliance,
        compliance_class=compliance_class,
        password_length=password_length,
        feedback=feedback,
        bar_color=bar_color,
        risk_color=risk_color
    )

if __name__ == "__main__":
    app.run(debug=True)