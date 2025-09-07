import os
import time
from google.cloud import texttospeech, storage
from dotenv import load_dotenv

load_dotenv()

def text_to_speech_long_wav(
        text_to_read,
        output_local_wav_path,
        project_id=os.getenv("GCP_PROJECT_ID"),
        gcs_bucket_name=os.getenv("GCS_BUCKET_NAME"),
):
    """
    Synthesizes long audio as a WAV file using Google's Long Audio API
    and saves it directly to a local path.
    """
    if not project_id or not gcs_bucket_name:
        raise ValueError("GCP_PROJECT_ID and GCS_BUCKET_NAME must be set in your .env file.")

    print("\n--- Starting Long Audio Synthesis (Output: WAV) ---")

    os.environ['GOOGLE_APPLICATION_CREDENTIALS'] = 'gen-lang-client-0457982291-4ea0e48eaef2.json'
    client = texttospeech.TextToSpeechLongAudioSynthesizeClient()

    gcs_filename = f"audio-output-{int(time.time())}.wav"
    output_gcs_uri = f"gs://{gcs_bucket_name}/{gcs_filename}"

    synthesis_input = texttospeech.SynthesisInput(text=text_to_read)
    voice = texttospeech.VoiceSelectionParams(language_code="en-US", name="en-US-Studio-O")

    audio_config = texttospeech.AudioConfig(
        audio_encoding=texttospeech.AudioEncoding.LINEAR16
    )

    parent = f"projects/{project_id}/locations/us-central1" #TODO europe

    print(f"Submitting synthesis job. Output will be saved to: {output_gcs_uri}")
    request = texttospeech.SynthesizeLongAudioRequest(
        parent=parent,
        input=synthesis_input,
        audio_config=audio_config,
        voice=voice,
        output_gcs_uri=output_gcs_uri,
    )

    try:
        operation = client.synthesize_long_audio(request=request)
        print("Waiting for the long-running operation to complete...")
        operation.result(timeout=600)
        print("Synthesis job completed successfully on Google Cloud.")
    except Exception as e:
        print(f"An error occurred during the long audio synthesis API call: {e}")
        return False

    # Download the final WAV file from GCS to the local machine
    storage_client = storage.Client()
    bucket = storage_client.bucket(gcs_bucket_name)
    blob = bucket.blob(gcs_filename)
    try:
        print(f"Downloading {gcs_filename} from GCS bucket to {output_local_wav_path}...")
        blob.download_to_filename(output_local_wav_path)
        print(f'✅ Audio content successfully downloaded to "{output_local_wav_path}"')
        return True
    except Exception as e:
        print(f"An error occurred while downloading from GCS: {e}")
        return False
    finally:
        # Always try to clean up the file from the GCS bucket
        print(f"Cleaning up by deleting {gcs_filename} from GCS bucket.")
        try:
            if blob.exists():
                blob.delete()
        except Exception as e:
            print(f"Could not delete GCS file {gcs_filename}: {e}")


def process_tts(input_summary_path, output_audio_path):
    """
    Reads a summary text file and converts its content to a WAV audio file.
    """
    print(f"--- Starting Text-to-Speech for: {os.path.basename(input_summary_path)} ---")
    try:
        with open(input_summary_path, 'r', encoding='utf-8') as f:
            text_from_file = f.read()
        if not text_from_file.strip():
            print(f"Warning: Summary file '{input_summary_path}' is empty. Skipping TTS.")
            return None

        success = text_to_speech_long_wav(text_from_file, output_audio_path)
        return output_audio_path if success else None

    except FileNotFoundError:
        print(f"❌ Error: The file '{input_summary_path}' was not found.")
        return None
    except Exception as e:
        print(f"An unexpected error occurred during TTS processing: {e}")
        return None


if __name__ == '__main__':
    # This block is for testing this script individually
    test_input = "generated/Surrounded by Idiots by Thomas Erikson/summary.txt"
    test_output = "generated/Surrounded by Idiots by Thomas Erikson/summary_audio.wav"

    print("--- Testing Long Audio TTS Script (WAV output) ---")
    result_path = process_tts(test_input, test_output)
    if result_path:
        print(f"\n✅ TTS test complete! Audio saved to: {result_path}")
    else:
        print("\n❌ TTS test failed.")