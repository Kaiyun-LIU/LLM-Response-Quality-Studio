from dotenv import load_dotenv
load_dotenv()

from flask import Flask
from flask_cors import CORS
from route_prompt import prompt_bp
from route_analysis import analysis_bp

app = Flask(__name__)
CORS(app)

app.register_blueprint(prompt_bp)
app.register_blueprint(analysis_bp)

@app.route("/")
def home():
    return "Flask is running!"
