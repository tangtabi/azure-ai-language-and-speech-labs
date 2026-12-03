
import os
import sys
from pathlib import Path

import azure.cognitiveservices.speech as speechsdk
from dotenv import load_dotenv
from playsound3 import playsound


# Locate this application folder
APP_DIR = Path(__file__).resolve().parent
if APP_DIR.name == "solution":
    APP_DIR = APP_DIR.parent


def main():
    try:
        # Load Azure Speech credentials
        load_dotenv(APP_DIR / ".env")

        speech_key = os.getenv("SPEECH_KEY")
        speech_region = os.getenv("SPEECH_REGION")

        if not speech_key or not speech_region:
            sys.exit("SPEECH_KEY or SPEECH_REGION is missing from .env")

        # Configure Azure Speech
        speech_config = speechsdk.SpeechConfig(
            subscription=speech_key,
            region=speech_region
        )

        # Select the English neural voice
        speech_config.speech_synthesis_voice_name = "en-US-JennyNeural"

        # Save generated speech as MP3
        speech_config.set_speech_synthesis_output_format(
            speechsdk.SpeechSynthesisOutputFormat.Audio24Khz48KBitRateMonoMp3
        )

        speech_file_path = APP_DIR / "speech.mp3"

        audio_config = speechsdk.audio.AudioOutputConfig(
            filename=str(speech_file_path)
        )

        synthesizer = speechsdk.SpeechSynthesizer(
            speech_config=speech_config,
            audio_config=audio_config
        )

        # Generate speech
        text = "Welcome to our hotel. We are delighted to have you with us. How may we assist you today?"

        print("Generating speech with Azure AI Speech...")

        result = synthesizer.speak_text_async(text).get()

        if result.reason == speechsdk.ResultReason.SynthesizingAudioCompleted:
            print(f"Speech successfully saved to: {speech_file_path}")

            try:
                playsound(str(speech_file_path))
            except Exception as ex:
                print(f"Audio saved, but automatic playback failed: {ex}")
                print("Open speech.mp3 manually to listen.")

        elif result.reason == speechsdk.ResultReason.Canceled:
            details = result.cancellation_details
            print(f"Speech synthesis canceled: {details.reason}")
            print(f"Error details: {details.error_details}")

        else:
            print(f"Speech synthesis failed: {result.reason}")

    except Exception as ex:
        print(f"\nError: {ex}")


if __name__ == "__main__":
    main()
