"""Microphone and speaker, using Google Cloud Speech-to-Text and Text-to-Speech.

Credentials come from GOOGLE_APPLICATION_CREDENTIALS, never from the repository.
"""
RATE = 16000
CHUNK = RATE // 10
SECONDS = 5
TTS_RATE = 24000


class GoogleVoice:
    def __init__(self):
        import pyaudio
        from google.cloud import speech, texttospeech

        self.pyaudio, self.speech, self.tts = pyaudio, speech, texttospeech
        self.audio = pyaudio.PyAudio()
        self.stt_client = speech.SpeechClient()
        self.tts_client = texttospeech.TextToSpeechClient()

    def listen(self) -> str:
        stream = self.audio.open(format=self.pyaudio.paInt16, channels=1, rate=RATE,
                                 input=True, frames_per_buffer=CHUNK)
        try:
            data = b"".join(stream.read(CHUNK, exception_on_overflow=False)
                            for _ in range(RATE * SECONDS // CHUNK))
        finally:
            stream.close()
        response = self.stt_client.recognize(
            config=self.speech.RecognitionConfig(
                encoding=self.speech.RecognitionConfig.AudioEncoding.LINEAR16,
                sample_rate_hertz=RATE,
                language_code="en-US",
            ),
            audio=self.speech.RecognitionAudio(content=data),
        )
        return " ".join(r.alternatives[0].transcript for r in response.results if r.alternatives).strip()

    def say(self, text: str) -> None:
        response = self.tts_client.synthesize_speech(
            input=self.tts.SynthesisInput(text=text),
            voice=self.tts.VoiceSelectionParams(language_code="en-US", name="en-US-Studio-O"),
            audio_config=self.tts.AudioConfig(
                audio_encoding=self.tts.AudioEncoding.LINEAR16,
                sample_rate_hertz=TTS_RATE,
                speaking_rate=1.25,
            ),
        )
        stream = self.audio.open(format=self.pyaudio.paInt16, channels=1, rate=TTS_RATE, output=True)
        try:
            stream.write(response.audio_content[44:])  # skip the WAV header
        finally:
            stream.close()
