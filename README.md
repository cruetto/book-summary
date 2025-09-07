# Book Summarization and Audiobook Pipeline

This project is a Python-based pipeline that automates the process of converting an e-book (EPUB, FB2) into a summarized audiobook.

download https://ffmpeg.org <br> 
winget install "FFmpeg"


## How to Use

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/your-username/your-repo-name.git
    cd your-repo-name
    ```
2.  **Set up the environment:**
    - Create a Python virtual environment.
    - Install the required packages:
      ```bash
      pip install -r requirements.txt
      ```
3.  **Configure Credentials:**
    - Create a `.env` file in the project root.
    - Add your credentials (see `.env.example` if you create one).
    ```env
    - HF_API_TOKEN
    - HF_ENDPOINT_URL
    - gen-lang-client-0000000000-000000000000.json  
    - GCS_BUCKET_NAME
    - GCP_PROJECT_ID
    ```
    - Place your Google Cloud `*.json` key file in the root directory.

4.  **Run the Pipeline:**
    - Place your e-book files in the `input_books` folder.
    - Execute the main pipeline script:
      ```bash
      python pipeline.py
      ```