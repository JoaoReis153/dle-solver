from pathlib import Path
import json
import re
import time
import os
import math
import random
import sys
from datetime import datetime
from urllib.parse import urlparse

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium import webdriver
from selenium.webdriver.firefox.service import Service
from selenium.webdriver.firefox.options import Options
from webdriver_manager.firefox import GeckoDriverManager
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import (
    ElementClickInterceptedException,
    NoSuchElementException,
    TimeoutException,
    WebDriverException,
)
import os
import sys

LAST_UPDATED_FORMAT = "%Y-%m-%d %H:%M:%S"


def parse_last_updated(value):
    if not isinstance(value, str) or not value:
        return None

    value = value.strip().lstrip("\ufeff")
    if not value:
        return None

    try:
        return datetime.strptime(value, LAST_UPDATED_FORMAT)
    except ValueError:
        return None


def read_last_updated(file_path):
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, UnicodeError, json.JSONDecodeError):
        return None

    if not isinstance(data, dict):
        return None

    return parse_last_updated(data.get("updated"))


def format_last_updated(date_time=None):
    return (date_time or datetime.now()).strftime(LAST_UPDATED_FORMAT)


def read_database(file_path):
    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    if not isinstance(data, dict):
        raise ValueError(f"{file_path}: database must be a JSON object")

    expected = data.get("attributes")
    if not isinstance(expected, int) or expected < 0:
        raise ValueError(f"{file_path}: invalid attributes count {expected!r}")

    records = data.get("champions")
    if not isinstance(records, list):
        raise ValueError(f"{file_path}: 'champions' must be a JSON array")

    for index, record in enumerate(records, start=1):
        if not isinstance(record, list):
            raise ValueError(f"{file_path}: champion {index} must be a JSON array")
        if len(record) != expected + 1:
            raise ValueError(
                f"{file_path}: champion {index}: expected {expected + 1} values, got {len(record)}"
            )

    return records


def write_database_with_date(file_path, records, game, attributes, updated=None):
    data = {
        "updated": updated or format_last_updated(),
        "game": game,
        "attributes": attributes,
        "champions": records,
    }

    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")


def getFileFromLink(url):

    # Get the directory of the current file
    current_dir = os.path.dirname(os.path.abspath(__file__))

    fileName = getFileNameFromLink(url)

    return Path(current_dir) / "data" / fileName

def getFileNameFromLink(url):
    # Extract the part between '//' and the first '.'
    fileName = getNameFromUrl(url) + ".json"
    return fileName

def getNameFromUrl(url):
    # Parse the URL to get the netloc (network location part)
    parsed_url = urlparse(url)
    hostname = parsed_url.netloc

    # Extract the part between '//' and the first '.'
    name = hostname.split('.')[0]
    return name


def sendGuess(driver, input_element, guess, answer):
    guess = guess.attributes[0]
    print("#Guess: " + guess)
    time.sleep(0.1)
    input_element.clear()
    input_element.send_keys(guess)
    time.sleep(1)
    wait = WebDriverWait(driver, 10)
    clickGuessButton(driver, wait)
    time.sleep(1)


def getLastChampGiven(answer, driver):
    championsInfoList = driver.find_elements(By.CSS_SELECTOR, ".classic-answer")

    lastElement = championsInfoList[len(championsInfoList)-1]

    nameElement = lastElement.find_element(By.CSS_SELECTOR, ".square-container .square .champion-icon-name")

    info = nameElement.get_attribute("textContent").strip()

    champ = answer.getChampByName(info)

    return champ, lastElement

def colorsAllGreen(colors):
    for c in colors:
        if c != "g":
            return False
    return True

def processGuess(answer, driver):

    guess, lastElement = getLastChampGiven(answer, driver)

    # Find all 'div' elements inside the 'square-container'
    attributesDivs = lastElement.find_element(By.CLASS_NAME, "square-container").find_elements(By.TAG_NAME, "div")

    info = ""
    for div in attributesDivs:
        info += div.get_attribute("class") + "\n"


    geral = info.split("\n")
    loaded = False
    cleaned_list = []
    while not loaded:

        time.sleep(0.2)
        # Find all 'div' elements inside the 'square-container'
        attributesDivs = lastElement.find_element(By.CLASS_NAME, "square-container").find_elements(By.XPATH, "./div")

        info = ""
        for div in attributesDivs:
            info += div.get_attribute("class") + "\n"

        geral = info.split("\n")


        array_of_lists = info.replace("square-content", "").replace("square", "").replace("champion-icon-names",  "").replace(" animate__animated animate__flipInY -", "").split("\n")

        cleaned_list = [item for item in array_of_lists if item != '']

        loaded = any(c.isalpha() for c in cleaned_list[-1])

    firstCharacteristicIndex = find_first_zero(cleaned_list)

    colors = cleaned_list[firstCharacteristicIndex:]

    colors = "".join([s[2:3] for s in colors])

    colors = colors.replace("a", "")

    print_colored_squares(colors)

    return guess, colors

def find_first_zero(arr):
    for index, value in enumerate(arr):
        if "0" in str(value):
            return index
    return -1


# Define ANSI escape codes for colors
RED = "\033[41m  \033[0m"    # Red square
YELLOW = "\033[43m  \033[0m" # Yellow square
GREEN = "\033[42m  \033[0m"  # Green square

def print_colored_squares(sequence):
    sys.stdout.reconfigure(encoding='utf-8')
    print("(", end = "")
    for char in sequence:
        if char == 'b':
            print(RED, end='')      # Print red square for 'b'
        elif char == 'p':
            print(YELLOW, end='')   # Print yellow square for 'p'
        elif char == 'g':
            print(GREEN, end='')     # Print green square for 'g'
        elif char == 's':
            print("↑", end='')       # Print up arrow for 's'
        elif char == 'i':
            print("↓", end='')       # Print down arrow for 'i'
        else:
            print("  ", end='')      # Print space for any other character
    print(")")  # New line after printing all squares


def newDriver(site="https://www.google.com/", waitTime = 2, headless = False):
    print("Loading the browser...")
    options = Options()

    if headless:
        options.add_argument("--headless")
    
    # Firefox equivalents for Chrome options
    options.set_preference("network.http.phishy-userpass-length", 255)
    options.set_preference("security.tls.insecure.fallback_host", True)
    options.set_preference("logging.config", "")  # Disable logging
    
    service = Service("/opt/homebrew/bin/geckodriver") 

    driver = webdriver.Firefox(
        service=service,
        options=options
    )
    
    print("Loading the page...")

    driver.get(site)
    wait = WebDriverWait(driver, waitTime)

    removePopUp(driver)
    
    print("Pop-up removed")
    
    return options, driver, wait



POPUP_SELECTORS = (
    ".fc-cta-consent",
    ".fc-button-label",
    ".modal-button",
)


def dismissPopUp(driver):
    for selector in POPUP_SELECTORS:
        try:
            elements = driver.find_elements(By.CSS_SELECTOR, selector)
        except WebDriverException:
            continue

        for element in elements:
            try:
                if not element.is_displayed():
                    continue
                element.click()
                return True
            except WebDriverException:
                try:
                    driver.execute_script("arguments[0].click();", element)
                    return True
                except WebDriverException:
                    continue

    return False


def removePopUp(driver):
    for selector in POPUP_SELECTORS:
        try:
            WebDriverWait(driver, 1).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, selector))
            )
        except TimeoutException:
            continue

        if dismissPopUp(driver):
            return


def clickGuessButton(driver, wait):
    send_button = wait.until(EC.element_to_be_clickable((By.CLASS_NAME, "guess-button")))

    try:
        send_button.click()
    except ElementClickInterceptedException:
        dismissPopUp(driver)
        send_button = wait.until(EC.element_to_be_clickable((By.CLASS_NAME, "guess-button")))
        try:
            send_button.click()
        except ElementClickInterceptedException:
            driver.execute_script("arguments[0].click();", send_button)



def extract_keywords_from_image_path(image_path):

    match = re.search(r'/([^.\/]+)\.', image_path)
    if match:
        return match.group(1)
    return "X"


