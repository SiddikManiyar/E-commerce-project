"""Standalone script to train the ML prediction model."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.services.ml_predictor import train_and_save_model

if __name__ == "__main__":
    model, accuracy = train_and_save_model()
    print(f"Model saved. Test accuracy: {accuracy:.2%}")
