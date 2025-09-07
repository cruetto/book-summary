# Before start resume endpoint https://endpoints.huggingface.co/Valutto/endpoints/book-summarizer

import os
import glob

# Import the main functions from our refactored scripts
from book_converter import convert_book
from summarize import process_summary
from google_tts import process_tts

# Define the main directories for the pipeline
INPUT_DIR = "input_books"
OUTPUT_DIR = "generated"


def main():
    """
    The main pipeline function to process all books, skipping steps for
    files that already exist.
    """
    print("Starting the Book-to-Audiobook Pipeline!")
    os.makedirs(INPUT_DIR, exist_ok=True)
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    book_paths = glob.glob(os.path.join(INPUT_DIR, '*'))

    if not book_paths:
        print(f"No books found in the '{INPUT_DIR}' directory. Please add some books and run again.")
        return

    print(f"Found {len(book_paths)} book(s) to process.\n")

    for i, book_path in enumerate(book_paths):
        book_filename = os.path.basename(book_path)
        book_name_without_ext = os.path.splitext(book_filename)[0]

        print(f"--- Processing Book {i + 1}/{len(book_paths)}: {book_filename} ---")

        # 1. Define all expected output paths for this book upfront
        book_output_dir = os.path.join(OUTPUT_DIR, book_name_without_ext)
        os.makedirs(book_output_dir, exist_ok=True)

        converted_txt_path = os.path.join(book_output_dir, f"{book_name_without_ext}.txt")
        summary_output_path = os.path.join(book_output_dir, "summary.txt")
        audio_output_path = os.path.join(book_output_dir, "summary_audio.wav")

        # 2. STEP 1: Convert book to clean text (with check)
        if os.path.exists(converted_txt_path):
            print(f"Skipping conversion: Text file already exists at '{converted_txt_path}'")
        else:
            print("Converting book to text...")
            # The convert_book function returns the path on success, or None on failure
            if not convert_book(book_path, book_output_dir):
                print(f"Failed to convert {book_filename}. Skipping to next book.\n")
                continue  # Stop processing this book and go to the next one

        # 3. STEP 2: Summarize the clean text (with check)
        if os.path.exists(summary_output_path):
            print(f"Skipping summarization: Summary file already exists at '{summary_output_path}'")
        else:
            print("Summarizing text (this may take a while)...")
            if not process_summary(converted_txt_path, summary_output_path):
                print(f"Failed to summarize {book_filename}. Skipping to next book.\n")
                continue

        # 4. STEP 3: Convert the summary to speech (with check)
        if os.path.exists(audio_output_path):
            print(f"Skipping TTS: Audio file already exists at '{audio_output_path}'")
        else:
            print("Generating audio from summary...")
            if not process_tts(summary_output_path, audio_output_path):
                print(f"Failed to generate audio for {book_filename}. Skipping to next book.\n")
                continue

        print(f"✅ Finished processing {book_filename}!\n")

    print("Pipeline finished! All books have been processed.")


if __name__ == '__main__':
    main()