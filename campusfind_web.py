# CampusFind - Lost & Found Management System
# FILE 2 of 2: campusfind_web.py  (the web pages)
#
# This file replaces the console menu of main.py.
# Each menu option is now one web page, and each web page is one function.
# The rules themselves are in campusfind_logic.py. This file only:
#   1. reads what the user typed in the form,
#   2. checks it,
#   3. calls a function from campusfind_logic.py,
#   4. sends back an HTML page.
#
# To run:  python campusfind_web.py
# Then open http://127.0.0.1:5000 in a browser.
# Reports are saved in campusfind.db, so they stay after the program stops.


# ---------------------------------------------------------------
# Imports and setup
# ---------------------------------------------------------------

# Flask:           the tool that turns my Python functions into web pages.
# request:         holds what the user typed in the form.
# render_template: fills an HTML file from the "templates" folder and sends it back.
from flask import Flask, request, render_template

# I import my own logic file. I always write campusfind_logic.something
# so it is clear which variable or function comes from my logic file.
import campusfind_logic

# I am creating my web application. __name__ tells Flask where this file is,
# so it can find the "templates" and "static" folders next to it.
web_app = Flask(__name__)

# I make sure my database table exists before any page is opened.
# If the table is already there, this does nothing.
campusfind_logic.create_table()


# ---------------------------------------------------------------
# Home page (the menu)
# ---------------------------------------------------------------

def home_page():
    # I show the menu and how many reports exist right now.
    total = len(campusfind_logic.get_all_reports())
    return render_template("home_menu.html", total=total)


# ---------------------------------------------------------------
# Menu option 1: Report a Lost Item
# ---------------------------------------------------------------

def lost_page():
    message = ""
    saved_id = ""  # NEW: the new Report ID as text, shown in a big box after saving

    # GET means the user just opened the page, so I only show the empty form.
    # POST means the user clicked the Save button and sent the form.
    if request.method == "POST":

        # I read each box from the form. strip() removes extra spaces.
        name = request.form.get("name", "").strip()
        category = request.form.get("category", "").strip()
        description = request.form.get("description", "").strip()
        location = request.form.get("location", "").strip()
        contact_name = request.form.get("contact_name", "").strip()
        contact_number = request.form.get("contact_number", "").strip()

        # Same rule as get_required_input() in main.py: nothing can be empty.
        if (name == "" or category == "" or description == "" or location == "" or
                contact_name == "" or contact_number == ""):
            message = "No field can be empty. Please fill in every field."
        else:
            # NEW: I check lengths, the contact name and the contact number.
            # Lost reports have no collection location, so I send "".
            message = campusfind_logic.check_report_fields(name, category, description, location,
                                                           "", contact_name, contact_number)
            if message == "":
                new_id = campusfind_logic.add_lost_report(name, category, description, location,
                                                          contact_name, contact_number)
                # NEW: instead of a normal message, I show the ID in a big box,
                # so the user can note it down. They need it for Similar Items, Status, Edit and Delete.
                saved_id = str(new_id)

    return render_template("lost_item_form.html", message=message, saved_id=saved_id)


# ---------------------------------------------------------------
# Menu option 2: Report a Found Item
# ---------------------------------------------------------------

def found_page():
    message = ""
    saved_id = ""  # NEW: the new Report ID as text, shown in a big box after saving

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        category = request.form.get("category", "").strip()
        description = request.form.get("description", "").strip()
        found_location = request.form.get("found_location", "").strip()
        collection_location = request.form.get("collection_location", "").strip()
        contact_name = request.form.get("contact_name", "").strip()
        contact_number = request.form.get("contact_number", "").strip()

        if (name == "" or category == "" or description == "" or found_location == "" or
                collection_location == "" or contact_name == "" or contact_number == ""):
            message = "No field can be empty. Please fill in every field."
        else:
            # NEW: I check lengths, the contact name and the contact number.
            message = campusfind_logic.check_report_fields(name, category, description,
                                                           found_location, collection_location,
                                                           contact_name, contact_number)
            if message == "":
                new_id = campusfind_logic.add_found_report(name, category, description,
                                                           found_location, collection_location,
                                                           contact_name, contact_number)
                saved_id = str(new_id)

    return render_template("found_item_form.html", message=message, saved_id=saved_id)


# ---------------------------------------------------------------
# Menu option 3: View All Reports
# ---------------------------------------------------------------

def all_reports_page():
    # I read all reports from the database and send the list to the HTML page.
    # The page loops through it.
    reports = campusfind_logic.get_all_reports()
    total = len(reports)
    # show_similar_button=True shows the "Show similar Found items" button on Lost reports.
    return render_template("all_reports_list.html", reports=reports, total=total,
                           show_similar_button=True)


# ---------------------------------------------------------------
# Menu option 4: Search Reports
# ---------------------------------------------------------------

def search_page():
    message = ""
    matches = []
    searched = False  # I use this to know if I should show the results part.

    # The search form uses GET, so the values come in request.args (not request.form).
    keyword_text = request.args.get("keywords", "").strip()
    type_choice = request.args.get("type_choice", "3").strip()

    # If "keywords" is in request.args, the user clicked Search.
    # If not, the user just opened the page, so I only show the form.
    if "keywords" in request.args:
        if keyword_text == "":
            message = "Search keywords cannot be empty. Please try again."
        elif len(keyword_text) > 100:
            message = "Search keywords are too long. Please use at most 100 characters."
        elif type_choice != "1" and type_choice != "2" and type_choice != "3":
            message = "Invalid choice. Please choose Lost, Found or All."
        else:
            matches = campusfind_logic.search_reports(keyword_text, type_choice)
            searched = True

    match_count = len(matches)

    return render_template("search_page.html", message=message, matches=matches,
                           match_count=match_count, searched=searched,
                           keyword_text=keyword_text, type_choice=type_choice,
                           show_similar_button=True)


# ---------------------------------------------------------------
# Menu option 5: Update Report Status
# ---------------------------------------------------------------

def status_page():
    message = ""
    report = None
    allowed_statuses = []
    show_choices = False  # True only when I should show the status choices

    if request.method == "POST":
        # Step 2: the user picked a new status and clicked Save.
        id_text = request.form.get("report_id", "").strip()
        choice = request.form.get("status_choice", "").strip()

        # I check the ID again, because the form data could be wrong.
        message = campusfind_logic.check_report_id(id_text)
        if message == "":
            report = campusfind_logic.find_report_by_id(int(id_text))
            message = campusfind_logic.update_report_status(report, choice)

    elif "report_id" in request.args:
        # Step 1: the user typed a Report ID and clicked Find.
        id_text = request.args.get("report_id", "").strip()
        message = campusfind_logic.check_report_id(id_text)
        if message == "":
            report = campusfind_logic.find_report_by_id(int(id_text))
            allowed_statuses = campusfind_logic.get_allowed_statuses(report)
            show_choices = True

    return render_template("status_page.html", message=message, report=report,
                           allowed_statuses=allowed_statuses, show_choices=show_choices)


# ---------------------------------------------------------------
# Menu option 6: Edit a Report
# ---------------------------------------------------------------

def edit_page():
    message = ""
    report = None
    show_form = False  # True only when I should show the edit form

    if request.method == "POST":
        # Step 2: the user filled the edit form and clicked Save.
        id_text = request.form.get("report_id", "").strip()
        message = campusfind_logic.check_report_id(id_text)
        if message == "":
            report = campusfind_logic.find_report_by_id(int(id_text))

            # An empty box means "keep the old value" (same as pressing Enter in main.py).
            name = request.form.get("name", "").strip()
            category = request.form.get("category", "").strip()
            description = request.form.get("description", "").strip()
            location = request.form.get("location", "").strip()
            collection_location = request.form.get("collection_location", "").strip()
            contact_name = request.form.get("contact_name", "").strip()
            contact_number = request.form.get("contact_number", "").strip()

            # NEW: I check the new values first. Empty boxes are skipped (they keep the old value).
            message = campusfind_logic.check_report_fields(name, category, description,
                                                           location, collection_location,
                                                           contact_name, contact_number)
            if message == "":
                message = campusfind_logic.edit_report(report, name, category, description,
                                                       location, collection_location,
                                                       contact_name, contact_number)
            else:
                # Something was wrong, so nothing is saved. I show the edit form again.
                show_form = True

    elif "report_id" in request.args:
        # Step 1: the user typed a Report ID and clicked Find.
        id_text = request.args.get("report_id", "").strip()
        message = campusfind_logic.check_report_id(id_text)
        if message == "":
            report = campusfind_logic.find_report_by_id(int(id_text))
            show_form = True

    return render_template("edit_page.html", message=message, report=report,
                           show_form=show_form)


# ---------------------------------------------------------------
# Menu option 7: Delete a Report
# ---------------------------------------------------------------

def delete_page():
    message = ""
    report = None
    show_confirm = False  # True only when I should show the Yes / No buttons

    if request.method == "POST":
        # Step 2: the user clicked "Yes, delete" or "No, cancel".
        id_text = request.form.get("report_id", "").strip()
        confirm = request.form.get("confirm", "")
        message = campusfind_logic.check_report_id(id_text)
        if message == "":
            report = campusfind_logic.find_report_by_id(int(id_text))
            message = campusfind_logic.delete_report(report, confirm)
            report = None  # I do not show the report card again after this step.

    elif "report_id" in request.args:
        # Step 1: the user typed a Report ID and clicked Find.
        id_text = request.args.get("report_id", "").strip()
        message = campusfind_logic.check_report_id(id_text)
        if message == "":
            report = campusfind_logic.find_report_by_id(int(id_text))
            show_confirm = True

    return render_template("delete_page.html", message=message, report=report,
                           show_confirm=show_confirm)


# ---------------------------------------------------------------
# NEW: Similar Found Items
# ---------------------------------------------------------------

def similar_page():
    message = ""
    report = None
    similar = []
    searched = False  # True only after I really looked for similar items

    # The user typed a Lost Report ID (or clicked the button on a Lost report).
    if "report_id" in request.args:
        id_text = request.args.get("report_id", "").strip()
        message = campusfind_logic.check_report_id(id_text)
        if message == "":
            found_report = campusfind_logic.find_report_by_id(int(id_text))

            # This feature only makes sense for Lost reports that are still Open.
            if found_report["type"] != "Lost":
                message = "Report " + str(found_report["id"]) + " is a Found report. "
                message = message + "Please enter the ID of a Lost report."
            elif found_report["status"] != "Open":
                message = "Lost report " + str(found_report["id"]) + " is already Resolved, "
                message = message + "so there is nothing to look for."
            else:
                report = found_report
                similar = campusfind_logic.find_similar_found_reports(report)
                searched = True

    similar_count = len(similar)

    return render_template("similar_items.html", message=message, report=report,
                           similar=similar, similar_count=similar_count, searched=searched)


# ---------------------------------------------------------------
# Connecting web addresses (URLs) to my page functions
# ---------------------------------------------------------------

# Each line means: "when the browser opens this address, run this function".
# Parts of each line:  address,  a short name for it,  the function,  allowed methods.
# GET = open the page.  POST = send a form.
web_app.add_url_rule("/", "home_page", home_page)
web_app.add_url_rule("/lost", "lost_page", lost_page, methods=["GET", "POST"])
web_app.add_url_rule("/found", "found_page", found_page, methods=["GET", "POST"])
web_app.add_url_rule("/reports", "all_reports_page", all_reports_page)
web_app.add_url_rule("/search", "search_page", search_page)
web_app.add_url_rule("/status", "status_page", status_page, methods=["GET", "POST"])
web_app.add_url_rule("/edit", "edit_page", edit_page, methods=["GET", "POST"])
web_app.add_url_rule("/delete", "delete_page", delete_page, methods=["GET", "POST"])
web_app.add_url_rule("/similar", "similar_page", similar_page)


# ---------------------------------------------------------------
# Start the web server
# ---------------------------------------------------------------

# This runs only when I start this file directly (python campusfind_web.py).
# debug=True shows clear error pages while I am learning. It is only for my own computer.
if __name__ == "__main__":
    web_app.run(debug=True)
