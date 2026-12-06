import time
import os
import string

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, StaleElementReferenceException, ElementNotInteractableException, NoSuchElementException, NoSuchWindowException, WebDriverException
from datetime import datetime, timedelta

from utils import (
    clickGuessButton,
    getFileFromLink,
    newDriver,
    removePopUp,
    read_database,
    read_last_updated,
    write_database_with_date,
)


start_time = time.time()

RED = '\033[31m'
GREEN = '\033[32m'
RESET = '\033[0m'

# Name excluded
ATTRIBUTE_COUNT = {
    "dotadle": 7,
    "loldle": 7,
    "narutodle": 7,
    "onepiecedle": 8,
    "pokedle": 7,
    "smashdle": 7,
}

# Image keywords used for icon-only attribute squares.
IMAGE_KEYWORDS = {
    "Armament": "Armament",
    "Observation": "Observation",
    "Conqueror": "Conqueror",
    "base64": "base64",
    "EarthType": "Earth",
    "FireType": "Fire",
    "LightningType": "Lightning",
    "WaterType": "Water",
    "WindType": "Wind",
}


def normalize_attribute(value):
    if isinstance(value, list):
        return value
    if value is None:
        return []

    value = str(value).replace("\n", " ").strip()
    if not value:
        return []

    parts = [part.strip() for part in value.split(",") if part.strip()]
    if len(parts) == 1:
        return parts[0]
    return parts


def build_champion_record(name, attributes, expected=None):
    parts = [name.strip()] + attributes

    if expected is not None:
        # Some pages expose textless placeholder columns before the real
        # attributes (e.g. loldle). Drop them only while there are more
        # fields than expected.
        while len(parts) > expected + 1 and not parts[1]:
            del parts[1]

        if len(parts) != expected + 1:
            return None

    return [parts[0]] + [normalize_attribute(attr) for attr in parts[1:]]


def _confirm_reload():
    while True:
        try:
            answer = input("    Proceed with the load anyway? [y/N]: ").strip().lower()
        except EOFError:
            print()
            return False

        if answer in ("y", "yes"):
            return True
        if answer in ("", "n", "no"):
            return False

        print("    Please answer 'y' or 'n'.")


def get_file(site):

    # Construct the file path
    file = getFileFromLink(site)

    # If the database file does not exist yet, fetch and create it.
    if not file.exists():
        return file

    # Get the last updated time and records from the file.
    last_updated = read_last_updated(file)
    try:
        records = read_database(file)
    except (OSError, UnicodeError, ValueError):
        records = []

    # Check if updated less than 1 day ago
    if (
        last_updated is not None
        and datetime.now() - last_updated < timedelta(days=1)
        and len(records) >= 10
    ):
        print("File was updated less than 1 day ago.")
        if not _confirm_reload():
            print("Aborting operation.")
            return None

    return file

def write_database(site):

    print("Preparing to fetch names from: " + str(site))

    file = get_file(site)

    if(file == None):
        return
    
    print("Loading names into: " + str(file))

    # Ensure the existing file is removed before starting
    if os.path.exists(file):
        new_name = file.with_name(file.name + ".old")   # change this to whatever name you want
        os.rename(file, new_name)

    options, driver, wait = newDriver(site)

    removePopUp(driver)

    namesData = fetchAllNames(driver, wait)

    driver = spamNames(driver, namesData, site, wait)

    fetchInfo(driver, file)

    driver.quit()

def fetchInfo(driver, file):
    print("-> Fetching data\n")
    time.sleep(1)
    championsInfoList = driver.find_elements(By.CSS_SELECTOR, ".classic-answer")

    expected = ATTRIBUTE_COUNT.get(file.stem)
    records = []

    for championInfo in championsInfoList:

        attributes_squares = championInfo.find_elements(By.CSS_SELECTOR, ".square")

        nameElement = championInfo.find_element(By.CSS_SELECTOR, ".square-container .square .champion-icon-name")

        name = nameElement.get_attribute("textContent").strip()

        print(name)

        attributes = []
        for square in attributes_squares:
            if not square.is_displayed():
                continue

            if square.find_elements(By.CSS_SELECTOR, ".champion-icon-name"):
                continue

            square_text = square.text.strip()

            if square_text:
                attributes.append(square_text)
                continue

            owns = []
            for image in square.find_elements(By.TAG_NAME, "img"):
                image_src = image.get_attribute("src") or ""
                for keyword, value in IMAGE_KEYWORDS.items():
                    if keyword in image_src and value not in owns:
                        owns.append(value)

            attributes.append(",".join(owns))

        record = build_champion_record(name, attributes, expected)
        if record is None:
            print(f"  ! Skipping {name}: expected {expected} attributes, got {len(attributes)}")
            continue

        records.append(record)

    records.sort(key=lambda record: record[0])

    attribute_count = expected
    if attribute_count is None:
        attribute_count = len(records[0]) - 1 if records else 0

    print()
    print("Writing in the file...")
    write_database_with_date(file, records, file.stem, attribute_count)

    backup_file = file.with_name(file.name + ".old")
    if backup_file.exists():
        os.remove(backup_file)

    # End timing
    end_time = time.time()

    # Calculate the duration
    duration = end_time - start_time

    print("Fetching data <-\n")

    print(f"The algorithm took {duration} seconds.\n")

def fetchAllNames(driver, wait, spamLettersRate = 0.1):

    data = []

    alphabet = list(string.ascii_lowercase)

    print("\n-> Fetching names")
    for letter in alphabet:

        print(RESET + letter.upper() + ":" + RESET)
        input_element = wait.until(EC.visibility_of_element_located((By.XPATH, "//div[@class='IZ-select__input-wrap']//input")))
        input_element.clear()
        input_element.send_keys(letter)

        time.sleep(spamLettersRate)
        champions = driver.find_elements(By.CLASS_NAME, 'IZ-select__item')

        for champion in champions:
            #Remove useless whitespaces
            driver.execute_script("arguments[0].scrollIntoView(true);", champion)


            if(len(champion.text) != 0):

                if(champion.text[0] == letter.upper()):
                    print(GREEN + champion.text + GREEN)
                    champion_name = champion.text.strip()


                    champion_name = champion_name.split(":")[0] if ":" in champion_name else champion_name

                    if champion_name not in data and champion_name != '':
                        data.append(champion_name.strip())

                else:
                    print(RED + champion.text + RED)



    print(RESET)
    input_element.clear()
    print("Fetching names <-")
    return data

def spamNames(driver, data,  site, wait, winnerName = "", spamNamesRate = 0):
    finished = False
    newData = data.copy()
    while not finished:
        if winnerName == "":
            print("-> Looking for the winner\n")
        else:
            newData.remove(winnerName)
            newData.append(winnerName)
            print("-> Spamming names \n")
        try:

            waitList = len(data)
            for name in newData:
                if finished:
                    break

                print(name)

                input_element = wait.until(EC.visibility_of_element_located((By.XPATH, "//div[@class='IZ-select__input-wrap']//input")))
                input_element.send_keys(name)

                clickGuessButton(driver, wait)

                time.sleep(spamNamesRate)

            print("\nSpamming names <-")
            finished = True


        except (TimeoutException, StaleElementReferenceException, ElementNotInteractableException):

            if waitList == 0:
                finished = True

            else:
                winner = driver.find_elements(By.CLASS_NAME, "gg-name")
                if winner:
                    winnerName = winner[0].text
                    print("\nLooking for the winner <- (" + winnerName + ")")

                    time.sleep(1)

                    newData.remove(winnerName)
                    newData.append(winnerName)

                driver.quit()
                options, driver, wait = newDriver(site)

    return driver
