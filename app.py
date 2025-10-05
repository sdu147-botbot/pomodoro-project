from flask import Flask
app = Flask(__name__)

@app.route("/")
def home():
    return "서버 준비 완료!"

if __name__ == "__main__":
    app.run(port=5000)