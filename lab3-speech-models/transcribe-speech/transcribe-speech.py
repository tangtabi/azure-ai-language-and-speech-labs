
import os
import sys
from pathlib import Path

import azure.cognitiveservices.speech as speechsdk
from dotenv import load_dotenv
from playsound3 import playsound

APP_DIR = Path(__file__).resolve().parent

if APP_DIR.name == "solution":
    APP_DIR = APP_DIR.parent


def main():
    try:
        load_dotenv(APP_DIR / ".env")

        speech_key = os.getenv("SPEECH_KEY")
        speech_region = os.getenv("SPEECH_REGION")

        if not speech_key or not speech_region:
            sys.exit("SPEECH_KEY or SPEECH_REGION is missing from .env")

        file_path = APP_DIR / "speech.wav"

        if not file_path.exists():
            sys.exit(f"Audio file not found: {file_path}")

        print("Playing the original audio...")
        try:
            playsound(str(file_path))
        except Exception as ex:
            print(f"Playback unavailable: {ex}")

        speech_config = speechsdk.SpeechConfig(
            subscription=speech_key,
            region=speech_region
        )

        audio_config = speechsdk.audio.AudioConfig(
            filename=str(file_path)
        )

        recognizer = speechsdk.SpeechRecognizer(
            speech_config=speech_config,
            audio_config=audio_config
        )

        print("\nTranscribing speech with Azure AI Speech...")

        result = recognizer.recognize_once_async().get()

        if result.reason == speechsdk.ResultReason.RecognizedSpeech:
            print("\nTranscription:")
            print(result.text)

        elif result.reason == speechsdk.ResultReason.NoMatch:
            print("\nNo speech could be recognized.")
            print(result.no_match_details)

        elif result.reason == speechsdk.ResultReason.Canceled:
            details = result.cancellation_details
            print("\nTranscription canceled:", details.reason)
            print("Error details:", details.error_details)

    except Exception as ex:
        print(f"\nError: {ex}")


if __name__ == "__main__":
    main()
