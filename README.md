# X-Scheduler

X-Scheduler is a Flask-based project that automates scheduled posting to X (formerly Twitter) using Google Sheets as a content source.  
It provides a lightweight backend structure where content is pulled from Google Sheets and posted at regular intervals.

## Features
- Flask-based backend.
- Integration with Google Sheets for content management.
- Automated scheduling of posts.
- Easy to configure and extend.

## Tech Stack
- Python (Flask)
- Google Sheets API
- Tweepy (Twitter/X API)

## Setup Instructions
1. Clone this repository:
   ```bash
   git clone https://github.com/your-username/x-scheduler.git
   cd x-scheduler

2. Create and activate a virtual environment:
   ```bash 
    python -m venv env
    source env/bin/activate  # On Linux/Mac
    env\Scripts\activate     # On Windows


3. Install dependencies:
    ```bash
    pip install -r requirements.txt

4. Add your environment variables in a .env file:
    ```bash
    GOOGLE_SHEET_ID=your_google_sheet_id
    GOOGLE_API_CREDENTIALS=credentials.json
    TWITTER_API_KEY=your_api_key
    TWITTER_API_SECRET=your_api_secret
    TWITTER_ACCESS_TOKEN=your_access_token
    TWITTER_ACCESS_SECRET=your_access_secret


5. Run the Flask app:
    ```bash
    flask run

## Future Improvements

- Add retry mechanism for failed tweets.
- Support multiple accounts and schedules.
- Web dashboard for managing and monitoring scheduled posts.
