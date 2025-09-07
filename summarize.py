import os
import requests
import time
from transformers import AutoTokenizer
from tqdm import tqdm
from dotenv import load_dotenv

load_dotenv()

# --- Configuration ---
API_TOKEN = os.getenv("HF_API_TOKEN")
ENDPOINT_URL = os.getenv("HF_ENDPOINT_URL")


def query_hf_endpoint(payload):
    if not API_TOKEN or not ENDPOINT_URL:
        raise ValueError(
            "Environment variables HF_API_TOKEN and HF_ENDPOINT_URL not found. "
            "Please ensure they are defined in your .env file."
        )
    headers = {"Authorization": f"Bearer {API_TOKEN}"}
    response = requests.post(ENDPOINT_URL, headers=headers, json=payload)
    retries = 0
    while response.status_code == 503 and retries < 3:
        print("Model is loading, retrying in 10 seconds...")
        time.sleep(10)
        response = requests.post(ENDPOINT_URL, headers=headers, json=payload)
        retries += 1
    if response.status_code != 200:
        raise ConnectionError(f"API request failed with status {response.status_code}: {response.text}")
    return response.json()


def summarize_large_text_with_api(text_to_summarize, output_file="generated/summary.txt"):
    """
    Summarizes large text by chunking, validating chunks, and calling a remote endpoint.
    """
    model_name = "facebook/bart-large-cnn"
    print(f"Using local tokenizer for '{model_name}' to create chunks.")
    tokenizer = AutoTokenizer.from_pretrained(model_name)

    all_token_ids = tokenizer.encode(text_to_summarize, truncation=False)

    max_chunk_length = 900
    chunked_token_ids = [all_token_ids[i:i + max_chunk_length] for i in range(0, len(all_token_ids), max_chunk_length)]
    print(f"Text has been split into {len(chunked_token_ids)} token-based chunks.")

    all_summaries = []
    print("Querying remote Inference Endpoint for each chunk...")

    min_summary_len_tokens = 40

    for token_ids_chunk in tqdm(chunked_token_ids, desc="Summarizing Chunks via API"):
        try:
            if len(token_ids_chunk) < min_summary_len_tokens + 10:  # Add a small buffer
                tqdm.write(f"Skipping a very short chunk ({len(token_ids_chunk)} tokens)...")
                continue

            chunk_text = tokenizer.decode(token_ids_chunk, skip_special_tokens=True)

            payload = {
                "inputs": chunk_text,
                "parameters": {"min_length": min_summary_len_tokens, "max_length": 150}
            }
            summary_result = query_hf_endpoint(payload)
            summary_text = summary_result[0]['summary_text']
            all_summaries.append(summary_text)

        except Exception as e:
            tqdm.write(f"\nAn error occurred while processing a chunk via API: {e}")
            tqdm.write("Skipping this chunk and continuing...")
            continue

    final_summary = "\n\n---\n\n".join(all_summaries)
    try:
        output_dir = os.path.dirname(output_file)
        if output_dir and not os.path.exists(output_dir):
            os.makedirs(output_dir)
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(final_summary)
        print(f"\n✅ Full summary successfully saved to {output_file}")
    except IOError as e:
        print(f"\n❌ Error saving file: {e}")


def process_summary(input_txt_path, output_summary_path):
    """
    Reads a text file, summarizes its content, and saves the summary to another file.
    Returns the path to the summary file on success, otherwise None.
    """
    print(f"--- Starting Summarization for: {os.path.basename(input_txt_path)} ---")
    try:
        with open(input_txt_path, 'r', encoding='utf-8') as f:
            text_from_file = f.read()
        if not text_from_file.strip():
            print(f"Warning: Input file '{input_txt_path}' is empty. Skipping summary.")
            return None

        summarize_large_text_with_api(text_from_file, output_summary_path)
        return output_summary_path
    except FileNotFoundError:
        print(f"❌ Error: The file '{input_txt_path}' was not found.")
        return None
    except Exception as e:
        print(f"An unexpected error occurred during summarization: {e}")
        return None

# The __main__ block is now just for testing this script individually
if __name__ == '__main__':
    test_input = "generated/test_book/Surrounded by Idiots by Thomas Erikson.txt"
    test_output = "generated/test_book/Surrounded by Idiots by Thomas Erikson_summary.txt"

    print("--- Testing Summarization Script ---")
    result_path = process_summary(test_input, test_output)
    if result_path:
        print(f"\n✅ Summarization test complete! Summary saved to: {result_path}")
    else:
        print("\n❌ Summarization test failed.")