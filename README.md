# AI Security Engineer Trainee | Venkatakrishnan M

Draft • Python exercises, tests and a proposed chatbot architecture. Personal examples and ratings are pending.

## Assignment 1 · Run the three exercises

Open this folder in VS Code. In a PowerShell terminal with Python 3.11 or 3.12 installed, run the following from the repository root. Use python instead of py if needed for the first command. No activation is required.

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe books.py --query "Ursula Le Guin"
.\.venv\Scripts\python.exe scores.py
.\.venv\Scripts\python.exe users.py
```

### Books

[Python source](books.py) requests up to ten works from the [Open Library Search API](https://openlibrary.org/dev/docs/api/search). The year refers to first publication of the work. Each work key identifies one row in books.db. Two books can have the same title. A second request updates existing rows, then the program reads the entire saved collection in title order. Missing metadata displays as Unknown.

If the network is unavailable, run `.\.venv\Scripts\python.exe books.py --offline` with the same interpreter. The three illustrative records go into sample.db, keeping live results separate.

### Student scores

[Python source](scores.py) starts a temporary local HTTP endpoint on a free port, fetches /scores and closes the server. The brief supplied no scores URL, so the endpoint serves [fictional students](data/scores.json). A missing or invalid score stops the calculation to avoid silently changing the denominator. The sample mean is (88 + 65 + 95 + 78 + 84) / 5 = 82. The PNG is written to output/scores.png.

![Sample chart showing the five scores and mean](examples/scores.png)

### User import

[Python source](users.py) takes an optional CSV path. Use UTF-8 with name and email headers. Email is treated as case-insensitive for this exercise. A basic format check catches common mistakes and cannot verify delivery. Parameter binding preserves apostrophes. The first valid row wins. The [sample](data/users.csv) inserts two users, counts one duplicate and rejects one invalid record. Repeating the import adds zero rows. A parser error rolls back the batch.

### Personal code examples

Pending verification of the Python and database source links and permission to share them.

## Assignment 2 · [Chatbot design and vector search](design.md)

## Assignment 3 · Project showcase

Pending confirmation of project ownership, link and three specific challenges.
