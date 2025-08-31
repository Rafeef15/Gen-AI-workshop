import os
import json
from groq import Groq
import dotenv
import sounddevice as sd
import soundfile as sf
import numpy as np

# Load environment variables
dotenv.load_dotenv()

# Initialize Groq client
client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

# Record audio from microphone
def record_audio(filename, duration=5, sample_rate=16000):
    print(f"Recording for {duration} seconds...")
    # Record audio
    audio_data = sd.rec(int(duration * sample_rate),
                       samplerate=sample_rate,
                       channels=1,
                       dtype='int16')
    sd.wait()  # Wait until recording is finished
    print("Recording complete.")

    # Save as WAV file
    sf.write(filename, audio_data, sample_rate)
    print(f"Audio saved to {filename}")

# Play audio file
def play_audio(filename):
    print(f"Playing {filename}...")
    data, sample_rate = sf.read(filename)
    sd.play(data, sample_rate)
    sd.wait()  # Wait until playback is finished
    print("Playback complete.")

while True:
    # Record audio from microphone

    filename = "input.wav"
    record_audio(filename, duration=5)  # Record for 5 seconds
 # Transcribe the audio
    with open(filename, "rb") as file:
    # Create a transcription of the audio file
        transcription = client.audio.transcriptions.create(
        file=file, # Required audio file
        model="whisper-large-v3-turbo", # Required model to use for transcription
        prompt="Specify context or spelling",  # Optional
        response_format="verbose_json",  # Optional
        timestamp_granularities = ["word", "segment"], # Optional (must set response_format to "json" to use and can specify "word", "segment" (default), or both)
        language="en",  # Optional
        temperature=0.0  # Optional
        )
        # To print only the transcription text, you'd use print(transcription.text) (here we're printing the entire transcription object to access timestamps)
        print(json.dumps(transcription, indent=2, default=str))

    response_stt = transcription.text
    print(response_stt)

    # Generate response using LLM
    chat_completion = client.chat.completions.create(
        messages=[
            {
            "role":"system",
            "content":"You are an expert in aircraft design. Do not respond to any irrelevant questions. Make your answer as brief as possible",
            },
            {
            "role": "user",
            "content": response_stt
            }
    ],
        model="llama-3.3-70b-versatile",
    )

    print(chat_completion.choices[0].message.content)
    response_llm= chat_completion.choices[0].message.content

    # Generate speech from the response
    speech_file_path = "output.wav"
    model = "playai-tts"
    voice = "Fritz-PlayAI"
    text = response_llm
    response_format = "wav"

    response = client.audio.speech.create(
        model=model,
        voice=voice,
        input=text,
        response_format=response_format
    )

    response.write_to_file(speech_file_path)

    # Play the generated audio
    play_audio(speech_file_path)