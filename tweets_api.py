import gspread
import tweepy
import os
import time
from dotenv import load_dotenv
from datetime import datetime, timedelta
import logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

load_dotenv()

consumer_key = os.getenv('CONSUMER_KEY')
consumer_secret = os.getenv('CONSUMER_SECRET')
access_token = os.getenv('ACCESS_TOKEN')
access_token_secret = os.getenv('ACCESS_TOKEN_SECRET')

auth = tweepy.OAuth1UserHandler(
    consumer_key, consumer_secret, access_token, access_token_secret
)

api = tweepy.API(auth)

gc = gspread.service_account(filename='tweet-scheduler-470008-c39c50e591c9.json')

sh = gc.open_by_key('10JzdmhdK1tg2TOOJB4OCbWgw_Bpxh3tYA4X7cI65G5U')
worksheet = sh.sheet1

INTERVAL = int(os.getenv('INTERVAL'))
DEBUG = os.getenv('DEBUG') == '1'

def main():
    while True:
        tweet_records = worksheet.get_all_records()
        curr_ist_time = datetime.utcnow() + timedelta(hours=5, minutes=30)
        
        logger.info(f'{len(tweet_records)} tweets found at {curr_ist_time.time}')

        for idx,tweet in enumerate(tweet_records,start=2):
            msg = tweet['message']
            time_str = tweet['time']
            done  = tweet['done']
            date_time_obj = datetime.strptime(time_str, '%Y-%m-%d %H:%M:%S')

            if not done:
                 now_ist_time = datetime.utcnow() + timedelta(hours=5, minutes=30)
                 if date_time_obj < now_ist_time:
                     logger.info('this should be tweeted')
                     try:
                         api.update_status(msg)
                         worksheet.update_cell(idx,3,1)
                     except Exception as e:
                         logger.warning(f'exception during tweet! {e}')
        time.sleep(INTERVAL)

if __name__ == '__main__':
    main()