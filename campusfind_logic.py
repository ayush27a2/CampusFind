# CampusFind - Lost & Found Management System
# FILE 1 of 2: campusfind_logic.py  (my data and my rules)
#
# This file is the logic from my main.py.
# Phase 2 changes:
#   1. It does NOT use input() or print(). Each function receives values
#      from the web page and gives back a result.
#   2. Reports are now saved in an SQLite database file (campusfind.db),
#      so they are NOT lost when the program stops.
# The search rules, status rules and checks are the same as main.py.
#   3. NEW feature: "Similar Found Items" (at the end of this file).
#      It suggests Found reports that may be the same item as a Lost report.
#      It uses simple word matching. It does NOT use AI.


# sqlite3 is built into Python. I do not need to install anything for it.
import sqlite3

# os is built into Python. I use it to find the folder of this file.
import os

# difflib is also built into Python. I use it to notice small spelling mistakes,
# like "walet" instead of "wallet", in the "Similar Found Items" feature.
import difflib


# ---------------------------------------------------------------
# Database setup
# ---------------------------------------------------------------

# I am using this file to store all reports. It is created automatically
# the first time the program runs.
# I build the full path so the file is always made inside the CampusFind folder,
# even if the program is started from some other folder (like on PythonAnywhere).
project_folder = os.path.dirname(os.path.abspath(__file__))
database_file = os.path.join(project_folder, "campusfind.db")

# I am using this text so that every SELECT asks for the columns in the SAME order.
# Then row[0] is always id, row[1] is always type, and so on.
report_columns = "id, type, name, category, description, location, "
report_columns = report_columns + "collection_location, contact_name, contact_number, status"


def open_database():
    # I open a connection to my database file and return it.
    connection = sqlite3.connect(database_file)
    return connection


def create_table():
    # I create my ONE table, called reports. Each column is one dictionary key.
    # "IF NOT EXISTS" means: if the table is already there, do nothing.
    # "AUTOINCREMENT" makes SQLite give each new report the next ID by itself,
    # and it never reuses an ID, even after a delete (this replaces next_id).
    connection = open_database()
    connection.execute("""
        CREATE TABLE IF NOT EXISTS reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            type TEXT,
            name TEXT,
            category TEXT,
            description TEXT,
            location TEXT,
            collection_location TEXT,
            contact_name TEXT,
            contact_number TEXT,
            status TEXT
        )
    """)
    connection.commit()
    connection.close()


def row_to_report(row):
    # A row from the database is a list of values in column order.
    # I turn it into a dictionary, so the rest of my code works the same as main.py.
    report = {
        "id": row[0],
        "type": row[1],
        "name": row[2],
        "category": row[3],
        "description": row[4],
        "location": row[5],
        "collection_location": row[6],
        "contact_name": row[7],
        "contact_number": row[8],
        "status": row[9]
    }
    return report


def get_all_reports():
    # I read every report from the table and return them as a list of dictionaries.
    # This list is the same shape as the "reports" list in main.py.
    connection = open_database()
    rows = connection.execute("SELECT " + report_columns + " FROM reports ORDER BY id").fetchall()
    connection.close()

    reports = []
    for row in rows:
        reports.append(row_to_report(row))
    return reports


def insert_report(report):
    # I save one NEW report into the table and return the ID that SQLite gave it.
    # Each ? is filled with one value from the list, in the same order.
    connection = open_database()
    result = connection.execute("""
        INSERT INTO reports (type, name, category, description, location,
                             collection_location, contact_name, contact_number, status)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, [report["type"], report["name"], report["category"], report["description"],
          report["location"], report["collection_location"], report["contact_name"],
          report["contact_number"], report["status"]])
    connection.commit()
    new_id = result.lastrowid
    connection.close()
    return new_id


def save_report(report):
    # I save the changes of an EXISTING report back into the table.
    # The ID is only used in WHERE to find the row. It is never changed.
    connection = open_database()
    connection.execute("""
        UPDATE reports
        SET name = ?, category = ?, description = ?, location = ?,
            collection_location = ?, contact_name = ?, contact_number = ?, status = ?
        WHERE id = ?
    """, [report["name"], report["category"], report["description"], report["location"],
          report["collection_location"], report["contact_name"], report["contact_number"],
          report["status"], report["id"]])
    connection.commit()
    connection.close()


# ---------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------

def find_report_by_id(report_id):
    # SAME AS main.py, except that I loop through get_all_reports()
    # instead of the old reports list.
    # If no report matches, I return None.
    for report in get_all_reports():
        if report["id"] == report_id:
            return report
    return None


def check_report_id(text):
    # CHANGED from get_report_from_user() in main.py.
    # main.py asked for the ID with input(). Now the web page gives me the text.
    # I return an error message as text.
    # If everything is fine, I return "" (empty text), which means "no error".
    if not text.isdigit():
        return "Invalid input. Please enter a number for the Report ID."

    report_id = int(text)
    report = find_report_by_id(report_id)

    if report is None:
        return "No report found with ID " + str(report_id) + "."

    return ""


# ---------------------------------------------------------------
# NEW: Input checks (length, contact name, contact number)
# ---------------------------------------------------------------
# Each check returns an error message, or "" (empty text) if everything is fine.
# This is the same idea as check_report_id().

def check_text_length(value, field_label, max_length):
    # I make sure the text is not longer than max_length characters.
    if len(value) > max_length:
        return field_label + " is too long. Please use at most " + str(max_length) + " characters."
    return ""


def check_contact_name(contact_name):
    # I allow only letters, spaces and dots, for names like "Rahul Sharma" or "Dr. A. Rao".
    # isalpha() is True for a letter. I check every character one by one.
    for letter in contact_name:
        if not letter.isalpha() and letter != " " and letter != ".":
            return "Contact name can only have letters, spaces and dots."
    return ""


def check_contact_number(contact_number):
    # An Indian mobile number has exactly 10 digits and starts with 6, 7, 8 or 9.
    if not contact_number.isdigit() or len(contact_number) != 10:
        return "Contact number must be exactly 10 digits."

    # contact_number[0] is the first character. "in" checks if it is one of "6789".
    if contact_number[0] not in "6789":
        return "Contact number must start with 6, 7, 8 or 9."

    return ""


def check_report_fields(name, category, description, location, collection_location,
                        contact_name, contact_number):
    # I check every field of a report and return the FIRST problem I find, or "".
    # I skip empty values here:
    #   - for Lost and Found forms, empty boxes are already rejected before this,
    #   - for Edit, an empty box means "keep the old value".

    message = check_text_length(name, "Item name", 60)
    if message != "":
        return message

    message = check_text_length(category, "Category", 40)
    if message != "":
        return message

    message = check_text_length(description, "Description", 300)
    if message != "":
        return message

    message = check_text_length(location, "Location", 100)
    if message != "":
        return message

    message = check_text_length(collection_location, "Collection location", 100)
    if message != "":
        return message

    message = check_text_length(contact_name, "Contact name", 60)
    if message != "":
        return message

    if contact_name != "":
        message = check_contact_name(contact_name)
        if message != "":
            return message

    if contact_number != "":
        message = check_contact_number(contact_number)
        if message != "":
            return message

    return ""


# ---------------------------------------------------------------
# Home page numbers
# ---------------------------------------------------------------

def count_reports():
    # counting reports for the numbers shown on the home page
    open_lost = 0
    waiting_found = 0
    returned = 0

    for report in get_all_reports():
        if report["type"] == "Lost" and report["status"] == "Open":
            open_lost = open_lost + 1
        elif report["type"] == "Found" and report["status"] != "Returned":
            waiting_found = waiting_found + 1
        elif report["type"] == "Found" and report["status"] == "Returned":
            returned = returned + 1

    counts = {
        "open_lost": open_lost,
        "waiting_found": waiting_found,
        "returned": returned
    }
    return counts


# ---------------------------------------------------------------
# Menu option 1: Report a Lost Item
# ---------------------------------------------------------------

def add_lost_report(name, category, description, location, contact_name, contact_number):
    # CHANGED from report_lost_item() in main.py.
    # The answers now come from the web form as parameters, not from input().

    # I am creating a dictionary to store this one report.
    # There is no "id" here, because SQLite gives the ID when I insert it.
    report = {
        "type": "Lost",
        "name": name,
        "category": category,
        "description": description,
        "location": location,
        "collection_location": "",  # not used for Lost reports
        "contact_name": contact_name,
        "contact_number": contact_number,
        "status": "Open"  # initial status is set automatically
    }

    # I save it in the database and return the new ID so the web page can show it.
    new_id = insert_report(report)
    return new_id


# ---------------------------------------------------------------
# Menu option 2: Report a Found Item
# ---------------------------------------------------------------

def add_found_report(name, category, description, found_location, collection_location,
                     contact_name, contact_number):
    # CHANGED from report_found_item() in main.py (answers come as parameters).

    # Found Location and Collection Location are two separate fields.
    report = {
        "type": "Found",
        "name": name,
        "category": category,
        "description": description,
        "location": found_location,
        "collection_location": collection_location,
        "contact_name": contact_name,
        "contact_number": contact_number,
        "status": "Available"  # initial status is set automatically
    }

    new_id = insert_report(report)
    return new_id


# ---------------------------------------------------------------
# Menu option 4: Search Reports
# ---------------------------------------------------------------

def search_reports(keyword_text, type_choice):
    # CHANGED from search_reports() in main.py.
    # The keywords and the type choice now come from the web form.
    # Instead of printing each match, I put it in a list and return the list.
    # The search RULES inside the loop are exactly the same as main.py.

    # I convert to lowercase so the search is not case-sensitive.
    # split() breaks "blue bottle" into the words ["blue", "bottle"].
    words = keyword_text.lower().split()

    # I am using this list to collect the reports that match.
    matches = []

    for report in get_all_reports():

        # Step 1: filter by report type.
        if type_choice == "1" and report["type"] != "Lost":
            continue
        if type_choice == "2" and report["type"] != "Found":
            continue

        # Step 2: skip reports that are no longer active.
        if report["status"] == "Resolved" or report["status"] == "Returned":
            continue

        # Step 3: join all searchable fields into one lowercase text.
        searchable_text = (report["name"] + " " + report["category"] + " " +
                           report["description"] + " " + report["location"] + " " +
                           report["collection_location"])
        searchable_text = searchable_text.lower()

        # Step 4: every searched word must appear somewhere in the text.
        # "in" also allows partial words, so "bott" matches "bottle".
        all_words_found = True
        for word in words:
            if word not in searchable_text:
                all_words_found = False

        if all_words_found:
            matches.append(report)

    return matches


# ---------------------------------------------------------------
# Menu option 5: Update Report Status
# ---------------------------------------------------------------

def get_allowed_statuses(report):
    # This is the SAME if/else from update_report_status() in main.py.
    # I moved it into its own small function because the web page
    # also needs this list to show the status choices.
    # So a Lost report can never become Returned,
    # and a Found report can never become Resolved.
    if report["type"] == "Lost":
        allowed_statuses = ["Open", "Resolved"]
    else:
        allowed_statuses = ["Available", "Claimed", "Returned"]
    return allowed_statuses


def update_report_status(report, choice):
    # CHANGED from update_report_status() in main.py.
    # The choice now comes from the web form. I return a message instead of printing it.
    # The checks are the same as main.py.
    allowed_statuses = get_allowed_statuses(report)

    if not choice.isdigit():
        return "Invalid input. Status was not changed."

    choice_number = int(choice)

    if choice_number < 1 or choice_number > len(allowed_statuses):
        return "Invalid choice. Status was not changed."

    # List positions start at 0, so I subtract 1.
    report["status"] = allowed_statuses[choice_number - 1]

    # NEW: the dictionary is only a copy of the database row,
    # so I must save the change back into the database.
    save_report(report)
    return "Status updated to: " + report["status"]


# ---------------------------------------------------------------
# Menu option 6: Edit a Report
# ---------------------------------------------------------------

def edit_report(report, name, category, description, location, collection_location,
                contact_name, contact_number):
    # CHANGED from edit_report() in main.py.
    # The new values now come from the web form as parameters.
    # The rule is the same: if a new value is empty, I keep the old value.

    if name != "":
        report["name"] = name

    if category != "":
        report["category"] = category

    if description != "":
        report["description"] = description

    if report["type"] == "Lost":
        if location != "":
            report["location"] = location
    else:
        if location != "":
            report["location"] = location

        if collection_location != "":
            report["collection_location"] = collection_location

    if contact_name != "":
        report["contact_name"] = contact_name

    if contact_number != "":
        report["contact_number"] = contact_number

    # NEW: I save the changed dictionary back into the database.
    # I never change report["id"], so the ID stays the same.
    save_report(report)
    return "Report updated successfully!"


# ---------------------------------------------------------------
# Menu option 7: Delete a Report
# ---------------------------------------------------------------

def delete_report(report, confirm):
    # CHANGED from delete_report() in main.py.
    # The confirm answer now comes from the button the user clicked ("yes" or "no").
    confirm = confirm.strip().lower()

    if confirm == "yes" or confirm == "y":
        # main.py used reports.remove(report).
        # Now I delete only the row with this report's unique ID.
        connection = open_database()
        connection.execute("DELETE FROM reports WHERE id = ?", [report["id"]])
        connection.commit()
        connection.close()
        return "Report deleted."
    else:
        return "Delete cancelled. The report was not deleted."


# ---------------------------------------------------------------
# NEW FEATURE: Similar Found Items (smart word matching, no AI)
# ---------------------------------------------------------------
# Idea: I take the useful words of a Lost report and the useful words of
# every active Found report. If they share at least one word, I show the
# Found report as a possible match. More shared words = shown higher.
# It only SUGGESTS. It never changes a status and never links reports.

# I am using this list of common words that do not help to find an item.
ignored_words = ["a", "an", "the", "and", "or", "with", "without", "of", "in", "on",
                 "at", "to", "for", "from", "my", "mine", "is", "it", "its", "this",
                 "that", "has", "have", "had", "was", "were", "very", "some", "near",
                 "inside", "item", "small", "big", "new", "old", "one", "two",
                 "other", "others", "misc", "miscellaneous", "thing", "things", "stuff"]

# I am using this dictionary to treat similar words as the SAME word.
# The left side is a word people may type. The right side is the main word.
# Example: "backpack" and "bag" both become "bag", so they match.
similar_words = {
    "backpack": "bag",
    "rucksack": "bag",
    "handbag": "bag",
    "schoolbag": "bag",
    "purse": "wallet",
    "airpods": "earphone",
    "earbud": "earphone",
    "headphone": "earphone",
    "headset": "earphone",
    "mobile": "phone",
    "cellphone": "phone",
    "smartphone": "phone",
    "iphone": "phone",
    "specs": "spectacle",
    "glasses": "spectacle",
    "eyeglasses": "spectacle",
    "tiffin": "lunchbox",
    "flask": "bottle",
    "sipper": "bottle",
    "copy": "notebook",
    "register": "notebook",
    "adapter": "charger",
    "adaptor": "charger",
    "hoodie": "jacket",
    "sweatshirt": "jacket",
    "sweater": "jacket",
    "keychain": "key",
    "smartwatch": "watch",
    "usb": "pendrive",
    "flashdrive": "pendrive"
}


def clean_word(word):
    # I make one word ready for comparing.

    # Step 1: if it is in my dictionary, I use its main word. "backpack" -> "bag"
    if word in similar_words:
        return similar_words[word]

    # Step 2: plural rules.
    # "accessories" -> "accessory", "batteries" -> "battery".
    # word[0:len(word) - 3] means "the word without its last 3 letters".
    if len(word) > 4 and word.endswith("ies"):
        word = word[0:len(word) - 3] + "y"
    # "bottles" -> "bottle", "keys" -> "key". I do not touch words ending in "ss", like "glass".
    # word[0:len(word) - 1] means "the word without its last letter".
    elif len(word) > 3 and word.endswith("s") and not word.endswith("ss"):
        word = word[0:len(word) - 1]

    # Step 3: I check the dictionary again, for plurals like "backpacks" -> "backpack" -> "bag"
    if word in similar_words:
        return similar_words[word]

    return word


def get_useful_words(report):
    # I join name, category and description, and split them into words.
    text = report["name"] + " " + report["category"] + " " + report["description"]

    # replacing - and / with space so words like water-bottle split properly
    text = text.replace("-", " ")
    text = text.replace("/", " ")

    words = text.lower().split()

    useful_words = []
    for word in words:
        # I remove punctuation from both ends, like "bottle," -> "bottle".
        word = word.strip(".,!?;:()-")

        # I skip common words that do not help.
        if word in ignored_words:
            continue

        word = clean_word(word)

        # I skip very short words, and words I already have.
        if len(word) < 3:
            continue
        if word in useful_words:
            continue

        useful_words.append(word)

    return useful_words


def find_matching_word(lost_word, found_words):
    # I check if one word of the Lost report is in the Found report's word list.
    # I return the matching Found word, or "" if there is no match.

    # 1. The same word. "in" on a LIST checks whole words, so "pen" does not match "open".
    if lost_word in found_words:
        return lost_word

    # 2. A small spelling mistake, like "walet" and "wallet".
    # I only do this for words of 5 or more letters, because short words
    # look alike too easily (for example "black" and "back").
    # cutoff=0.9 means the two words must be at least 90% similar.
    if len(lost_word) >= 5:
        close_words = difflib.get_close_matches(lost_word, found_words, n=1, cutoff=0.9)
        if len(close_words) > 0:
            return close_words[0]

    return ""


def find_similar_found_reports(lost_report):
    # I return the active Found reports that share at least one useful word
    # with this Lost report. The best matches come first.
    lost_words = get_useful_words(lost_report)
    similar = []

    for report in get_all_reports():

        # I only look at Found reports that are still active (not Returned).
        if report["type"] != "Found":
            continue
        if report["status"] == "Returned":
            continue

        found_words = get_useful_words(report)

        # I count the shared words and also remember them as text to show the user.
        match_count = 0
        matched_text = ""
        for lost_word in lost_words:
            found_word = find_matching_word(lost_word, found_words)
            if found_word != "":
                match_count = match_count + 1

                # If it was a spelling match, I show both words, like "walet ≈ wallet".
                if found_word == lost_word:
                    shown_word = lost_word
                else:
                    shown_word = lost_word + " ≈ " + found_word

                if matched_text == "":
                    matched_text = shown_word
                else:
                    matched_text = matched_text + ", " + shown_word

        if match_count > 0:
            report["match_count"] = match_count
            report["matched_text"] = matched_text
            similar.append(report)

    # Best matches first: I start from the highest possible number of shared words
    # and go down to 1. Each time, I add the reports with exactly that number.
    sorted_similar = []
    count = len(lost_words)
    while count > 0:
        for report in similar:
            if report["match_count"] == count:
                sorted_similar.append(report)
        count = count - 1

    return sorted_similar
