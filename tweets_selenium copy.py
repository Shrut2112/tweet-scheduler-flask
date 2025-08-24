import gspread
import os
import time
from dotenv import load_dotenv
from datetime import datetime, timedelta
import logging
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from webdriver_manager.chrome import ChromeDriverManager

# ===== Setup Logging =====
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ===== Load .env =====
load_dotenv()

USERNAME = os.getenv("TWITTER_USERNAME")
PASSWORD = os.getenv("TWITTER_PASSWORD")

gc = gspread.service_account(filename='tweet-scheduler-470008-c39c50e591c9.json')
sh = gc.open_by_key('10JzdmhdK1tg2TOOJB4OCbWgw_Bpxh3tYA4X7cI65G5U')
worksheet = sh.sheet1

INTERVAL = int(os.getenv('INTERVAL', 60))
DEBUG = os.getenv('DEBUG') == '1'

# ===== Selenium Login =====
def login_to_twitter():
    options = Options()
    options.add_argument("--start-maximized")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option('useAutomationExtension', False)
    
    # Add user agent to avoid detection
    options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/139.0.7258.139 Safari/537.36")
    
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
    
    wait = WebDriverWait(driver, 20)
    
    try:
        driver.get("https://x.com/login")  # Updated to x.com
        time.sleep(5)
        
        # Multiple selectors for username input
        username_selectors = [
            "input[name='text']",
            "input[autocomplete='username']",
            "input[data-testid='ocfEnterTextTextInput']",
            "input[placeholder*='username' i]"
        ]
        
        user_input = None
        for selector in username_selectors:
            try:
                user_input = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, selector)))
                break
            except TimeoutException:
                continue
        
        if not user_input:
            raise Exception("Could not find username input field")
            
        user_input.clear()
        user_input.send_keys(USERNAME)
        user_input.send_keys(Keys.RETURN)
        time.sleep(3)
        
        # Multiple selectors for password input
        password_selectors = [
            "input[name='password']",
            "input[type='password']",
            "input[data-testid='ocfEnterTextTextInput']"
        ]
        
        pass_input = None
        for selector in password_selectors:
            try:
                pass_input = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, selector)))
                break
            except TimeoutException:
                continue
        
        if not pass_input:
            raise Exception("Could not find password input field")
            
        pass_input.clear()
        pass_input.send_keys(PASSWORD)
        pass_input.send_keys(Keys.RETURN)
        time.sleep(8)  # Increased wait time
        
        logger.info("✅ Logged into Twitter/X")
        return driver, wait
        
    except Exception as e:
        logger.error(f"❌ Login failed: {e}")
        driver.quit()
        raise

# ===== Post Tweet =====
def post_tweet(driver, wait, message):
    try:
        # Navigate to compose tweet if not already there
        try:
            compose_button = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "[data-testid='SideNav_NewTweet_Button']")))
            compose_button.click()
            time.sleep(2)
        except TimeoutException:
            # Try alternative way to get to compose
            driver.get("https://x.com/compose/tweet")
            time.sleep(3)
        
        # Multiple selectors for tweet text area
        tweet_selectors = [
            "div[data-testid='tweetTextarea_0']",
            "div[aria-label='Tweet text']",
            "div[role='textbox'][aria-multiline='true']",
            "div[contenteditable='true'][aria-label*='tweet' i]",
            "div[contenteditable='true'][data-testid*='tweet']",
            "div.public-DraftEditor-content"
        ]
        
        tweet_box = None
        for selector in tweet_selectors:
            try:
                tweet_box = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, selector)))
                break
            except TimeoutException:
                continue
        
        if not tweet_box:
            raise Exception("Could not find tweet text area")
        
        tweet_box.click()
        time.sleep(1)
        tweet_box.clear()
        tweet_box.send_keys(message)
        time.sleep(2)
        
        # Multiple selectors for tweet button
        tweet_button_selectors = [
            "[data-testid='tweetButtonInline']",
            "[data-testid='tweetButton']",
            "div[role='button'][aria-label*='Post' i]",
            "div[role='button'][aria-label*='Tweet' i]"
        ]
        
        tweet_button = None
        for selector in tweet_button_selectors:
            try:
                tweet_button = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, selector)))
                break
            except TimeoutException:
                continue
        
        if not tweet_button:
            raise Exception("Could not find tweet button")
            
        tweet_button.click()
        time.sleep(5)
        
        logger.info(f"✅ Tweet posted: {message}")
        return True
        
    except Exception as e:
        logger.warning(f"⚠️ Failed to tweet: {e}")
        # Take screenshot for debugging
        try:
            driver.save_screenshot(f"error_screenshot_{int(time.time())}.png")
            logger.info("📸 Screenshot saved for debugging")
        except:
            pass
        return False

# ===== Handle potential captcha or verification =====
def handle_verification(driver, wait):
    try:
        # Check for phone verification
        if "verification" in driver.current_url.lower():
            logger.warning("⚠️ Phone verification required. Please complete manually.")
            input("Press Enter after completing verification...")
            
        # Check for captcha
        captcha_elements = driver.find_elements(By.CSS_SELECTOR, "[data-testid*='captcha'], .captcha, #captcha")
        if captcha_elements:
            logger.warning("⚠️ Captcha detected. Please solve manually.")
            input("Press Enter after solving captcha...")
            
    except Exception as e:
        logger.info(f"No verification needed: {e}")

# ===== Main Loop =====
def main():
    driver = None
    wait = None
    
    try:
        driver, wait = login_to_twitter()
        handle_verification(driver, wait)
        
        while True:
            try:
                tweet_records = worksheet.get_all_records()
                curr_ist_time = datetime.utcnow() + timedelta(hours=5, minutes=30)
                logger.info(f'{len(tweet_records)} tweets found at {curr_ist_time.time()}')
                
                for idx, tweet in enumerate(tweet_records, start=2):
                    msg = tweet['message']
                    time_str = tweet['time']
                    done = tweet['done']
                    
                    try:
                        date_time_obj = datetime.strptime(time_str, '%Y-%m-%d %H:%M:%S')
                    except ValueError:
                        logger.warning(f"Invalid date format for tweet {idx}: {time_str}")
                        continue
                    
                    if not done:
                        now_ist_time = datetime.utcnow() + timedelta(hours=5, minutes=30)
                        if date_time_obj < now_ist_time:
                            logger.info(f'📌 Ready to tweet: {msg}')
                            if post_tweet(driver, wait, msg):
                                worksheet.update_cell(idx, 3, 1)  # Mark as done
                                time.sleep(10)  # Wait between tweets to avoid rate limiting
                
                time.sleep(INTERVAL)
                
            except Exception as e:
                logger.error(f"Error in main loop: {e}")
                time.sleep(30)  # Wait before retrying
                
    except KeyboardInterrupt:
        logger.info("Script interrupted by user")
    except Exception as e:
        logger.error(f"Critical error: {e}")
    finally:
        if driver:
            driver.quit()
            logger.info("Browser closed")

if __name__ == '__main__':
    main()