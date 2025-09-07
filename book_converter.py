import os
import re
import ebooklib
from ebooklib import epub
from bs4 import BeautifulSoup
from lxml import etree
from unidecode import unidecode
import glob


# --- New Cleaning Function ---

def clean_and_normalize_text(text):
    """
    Cleans and normalizes a string of text for AI processing.
    - Transliterates special characters (e.g., 'ö', 'č', 'ą') to ASCII ('o', 'c', 'a').
    - Removes excessive whitespace.
    """
    # 1. Transliterate to the closest ASCII representation.
    # This handles 'ё', 'ą', 'č', 'ę', 'į', 'š', 'ö', 'ü' and many more.
    text = unidecode(text)

    # 2. Replace multiple spaces, tabs, or newlines with a single space or newline.
    # Replace 3 or more newlines with just two (a single paragraph break).
    text = re.sub(r'\n{3,}', '\n\n', text)
    # Replace 2 or more spaces with a single space.
    text = re.sub(r'[ \t]{2,}', ' ', text)

    # 3. Strip leading/trailing whitespace from each line for cleanliness.
    lines = (line.strip() for line in text.splitlines())
    text = '\n'.join(lines)

    return text


# --- Individual Converter Functions (Now with Cleaning) ---
def convert_epub_to_txt(epub_path, txt_path):
    """Converts an EPUB file to a clean, normalized plain text file."""
    try:
        print(f"Processing EPUB: {epub_path}")
        book = epub.read_epub(epub_path)
        full_text_parts = []

        for item in book.get_items_of_type(ebooklib.ITEM_DOCUMENT):
            content = item.get_content()
            soup = BeautifulSoup(content, 'html.parser')
            text = soup.get_text(separator='\n')
            if text.strip():
                full_text_parts.append(text)

        raw_text = "\n\n".join(full_text_parts)

        # Apply the cleaning and normalization function
        cleaned_text = clean_and_normalize_text(raw_text)

        with open(txt_path, 'w', encoding='utf-8') as f:
            f.write(cleaned_text)

        print(f"Successfully converted and cleaned EPUB to {txt_path}")
        return True
    except Exception as e:
        print(f"Error converting EPUB file '{epub_path}': {e}")
        return False


def convert_fb2_to_txt(fb2_path, txt_path):
    """Converts an FB2 file to a clean, normalized plain text file."""
    try:
        print(f"Processing FB2: {fb2_path}")
        tree = etree.parse(fb2_path)
        paragraphs = tree.xpath('//p//text()')
        raw_text = "\n".join(paragraphs)

        # Apply the cleaning and normalization function
        cleaned_text = clean_and_normalize_text(raw_text)

        with open(txt_path, 'w', encoding='utf-8') as f:
            f.write(cleaned_text)

        print(f"Successfully converted and cleaned FB2 to {txt_path}")
        return True
    except Exception as e:
        print(f"Error converting FB2 file '{fb2_path}': {e}")
        return False


# --- Main Conversion Logic (Now more flexible) ---
CONVERTER_MAPPING = {
    'epub': convert_epub_to_txt,
    'fb2': convert_fb2_to_txt,
}


def convert_book(book_filepath, output_dir):
    """
    Checks a book's extension, calls the appropriate converter, and saves
    the output to the specified directory.
    """
    if not os.path.exists(book_filepath):
        print(f"Error: File not found at '{book_filepath}'")
        return None

    _, extension = os.path.splitext(book_filepath)
    extension = extension.lower().lstrip('.')

    if extension in CONVERTER_MAPPING:
        converter_function = CONVERTER_MAPPING[extension]
        os.makedirs(output_dir, exist_ok=True)

        book_basename = os.path.basename(book_filepath)
        base_name_without_ext = os.path.splitext(book_basename)[0]
        output_txt_path = os.path.join(output_dir, f"{base_name_without_ext}.txt")

        success = converter_function(book_filepath, output_txt_path)
        return output_txt_path if success else None
    else:
        print(f"Error: Unsupported file format '.{extension}'.")
        print(f"Supported formats are: {list(CONVERTER_MAPPING.keys())}")
        return None


if __name__ == '__main__':
    INPUT_FOLDER = "input_books"
    BASE_OUTPUT_FOLDER = "generated"

    print("--- 📚 Starting Batch Book-to-Folder Conversion Utility 📚 ---")
    print(f"Input folder:  '{INPUT_FOLDER}'")
    print(f"Output folder: '{BASE_OUTPUT_FOLDER}'")

    os.makedirs(INPUT_FOLDER, exist_ok=True)
    os.makedirs(BASE_OUTPUT_FOLDER, exist_ok=True)

    book_paths = glob.glob(os.path.join(INPUT_FOLDER, '*'))

    if not book_paths:
        print("\nNo books found in the input folder. Please add some books and try again.")
    else:
        print(f"\nFound {len(book_paths)} file(s) to process.")
        success_count = 0
        skipped_count = 0

        for book_path in book_paths:
            book_basename = os.path.basename(book_path)
            book_name_without_ext = os.path.splitext(book_basename)[0]

            print(f"\n--- Processing '{book_basename}' ---")

            # Create the dedicated output directory path for this specific book
            dedicated_output_dir = os.path.join(BASE_OUTPUT_FOLDER, book_name_without_ext)

            result_path = convert_book(book_path, dedicated_output_dir)

            if result_path:
                success_count += 1
            else:
                # This counts unsupported file types as "skipped"
                skipped_count += 1

        print("\n--- ✅ Batch Conversion Complete ---")
        print(f"Successfully converted or found existing: {success_count} books.")
        print(f"Skipped unsupported files: {skipped_count} files.")