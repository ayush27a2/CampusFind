# CampusFind – College Lost & Found Management System

CampusFind is a web application for a college Lost & Found. Students and staff can report lost items, report found items, search reports, see Found items that may match their lost item, contact the person who submitted a report, and update the status once an item is claimed or returned.

It is built with Python, Flask and SQLite, and uses plain HTML and CSS for the pages.

**Live demo:** https://campusfind2026.pythonanywhere.com

---

## Features

- **Report a Lost Item**: item name, category, description, last-seen location, contact name and number. Status is set to **Open** automatically.
- **Report a Found Item**: same details, plus two separate locations: where it was found, and where it is kept now for collection. Status is set to **Available** automatically.
- **Report ID shown after saving**, so the user can note it down for later.
- **View all reports** (Lost and Found together).
- **Search**: not case-sensitive, partial words allowed, all words must match. Filter by Lost, Found or All. Resolved and Returned reports are hidden.
- **Similar Found Items**: for a Lost report, shows Found reports that share at least one useful word, best matches first, with the matched words shown. It understands some similar words (backpack = bag), plurals (bottles = bottle) and small spelling mistakes (walet = wallet). It does **not** use AI and it never changes anything. It only suggests.
- **Update status by Report ID**: Lost reports can be Open or Resolved. Found reports can be Available, Claimed or Returned.
- **Edit a report**: leave a box empty to keep the old value. The ID never changes.
- **Delete a report** after confirmation.
- **Input validation** in the browser and again in Python: no empty fields, 10-digit mobile number starting with 6–9, letters-only contact names, length limits.
- **Data is saved permanently** in an SQLite database.
- **Responsive design**: works on laptop, tablet and phone.

## Tech Stack

| Part | Used |
|---|---|
| Language | Python 3 |
| Web framework | Flask |
| Database | SQLite (Python's built-in `sqlite3`) |
| Pages | HTML5, CSS3, Jinja2 templates (comes with Flask) |
| Matching | Python's built-in `difflib` (for spelling mistakes) |

No JavaScript, no CSS framework, no AI.

## Screenshots

**Home page**

![Home page](screenshots/home.png)

**Report saved, with the Report ID**

![Report saved](screenshots/report_saved.png)

**Search results**

![Search](screenshots/search.png)

**Similar Found Items**

![Similar Found Items](screenshots/similar_items.png)

**On a phone**

![Mobile view](screenshots/mobile_view.png)

---

## How to set up and run locally

### 1. Install Python

Install **Python 3** from [python.org](https://www.python.org/downloads/).
On Windows, tick **"Add python.exe to PATH"** on the first screen of the installer.

Check it in a terminal:

```
python --version
```

(On Windows you can also use `py --version`. On Mac/Linux use `python3 --version`.)

### 2. Download the project

Either click **Code → Download ZIP** on this page and unzip it, or use git:

```
git clone https://github.com/ayush27a2/CampusFind.git
```

### 3. Open a terminal inside the project folder

```
cd CampusFind
```

On Windows you can also open the folder in File Explorer, click the address bar, type `cmd` and press Enter.

### 4. Install the dependency (only once)

The only library needed is Flask:

```
pip install -r requirements.txt
```

If `pip` is not found, try `python -m pip install -r requirements.txt` (or `py -m pip ...` on Windows, `pip3 ...` on Mac).

### 5. Run the project

```
python campusfind_web.py
```

You will see a line like `Running on http://127.0.0.1:5000`. Leave this terminal open.

### 6. Open it in the browser

Go to **http://127.0.0.1:5000**

### 7. Stop it

Press **Ctrl + C** in the terminal. Your reports stay saved.

---

## Environment variables

**This project does not use any environment variables.** There are no API keys, passwords or secrets, so no `.env` or `.env.example` file is needed.

## Database

- The database file `campusfind.db` is **created automatically** inside the project folder the first time you run the project.
- It has **one table**, `reports`, with the columns `id, type, name, category, description, location, collection_location, contact_name, contact_number, status`.
- `campusfind.db` is listed in `.gitignore`, so real reports and phone numbers are never uploaded to GitHub.
- To look inside it, you can use the free tool [DB Browser for SQLite](https://sqlitebrowser.org/).

## Project structure

```
CampusFind/
├── campusfind_web.py        # the web pages and routes (run this file)
├── campusfind_logic.py      # the rules and the database code
├── requirements.txt         # Python libraries needed (Flask)
├── README.md                # this file
├── .gitignore               # files not uploaded to GitHub
├── static/
│   └── campus_style.css     # design and phone layout
├── templates/               # HTML pages
│   ├── page_top.html        # top bar and menu (on every page)
│   ├── page_bottom.html     # end of every page
│   ├── report_card.html     # shows one report
│   ├── home_menu.html       # home page
│   ├── lost_item_form.html  # report a lost item
│   ├── found_item_form.html # report a found item
│   ├── all_reports_list.html
│   ├── search_page.html
│   ├── similar_items.html
│   ├── status_page.html
│   ├── edit_page.html
│   └── delete_page.html
└── screenshots/             # images used in this README
```

## How to use

1. **Lost something?** Go to **Report Lost** and fill the form. Note down the **Report ID** shown after saving.
2. Click **Show similar Found items**, or open **Similar Items** and type your Report ID, to see Found items that may be yours.
3. You can also **Search** with keywords and choose Found.
4. **Found something?** Go to **Report Found**, and add where you found it and where it is kept now.
5. When the owner gets the item back, use **Update Status**: the finder marks the Found report **Returned**, and the owner marks the Lost report **Resolved**.

## Design decisions

- A **Report ID identifies a report, not the physical item**. A lost wallet and the same wallet when found are two different reports, so reports are never compared by ID.
- **Lost and Found reports are never linked automatically.** Similar Found Items only suggests; a person checks and contacts the other person.
- **Status choices depend on the report type**, so a Lost report can never become "Returned".
- **The server never trusts the browser**: every check in the HTML is done again in Python. SQL uses `?` placeholders, so typed text can't harm the database.

## Limitations and future scope

- No login yet, so anyone using the site can edit or delete any report. A next step is a secret PIN per report, or a login system.
- Similar Found Items only knows the similar words listed in the code. Smarter matching that understands meaning (for example with an AI model) could be added later.
- Contact numbers are checked for Indian 10-digit mobile numbers only.

## Author

**Ayush Kumar** – MCA, PCCOE Pune
