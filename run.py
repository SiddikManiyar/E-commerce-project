from app import create_app
from app.config import Config

app = create_app()

if __name__ == "__main__":
    print(f"Database: {Config.DATABASE_BACKEND}")
    print("Open http://127.0.0.1:5000")
    app.run(debug=True, host="0.0.0.0", port=5000)
