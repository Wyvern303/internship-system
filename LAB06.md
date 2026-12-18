# DTI412 Lab 06

## Local setup in PowerShell

From the repository root, run the following. Skip environment creation if venv already exists.

```powershell
python -m venv venv
.\venv\Scripts\python -m pip install -r requirements.txt
$env:SECRET_KEY = python -c "import secrets; print(secrets.token_urlsafe(50))"
$env:DEBUG = 'True'
.\venv\Scripts\python manage.py migrate
.\venv\Scripts\python manage.py createsuperuser
.\venv\Scripts\python manage.py test
.\venv\Scripts\python manage.py runserver
```

Open http://127.0.0.1:8000/api/v1/internships/ and use Log in.
For Postman, import Lab06.postman_collection.json and set username and password locally.
Use Basic Auth on localhost and clear cookies if an old session triggers CSRF errors.
Keep credentials out of exported collections.

Run the requests in order on an empty development database. List returns 200 and an
empty array. Create returns 201 and saves the ID. Detail, Replace and Edit return
200. Approved only returns 200 and excludes pending requests. Delete removes the
created record and returns 204. Capture the list, creation and deletion responses.

## Implementation

The explicit APIView in internships/views_apiview.py demonstrates manual handlers.
The active routes use generic views for list/create and retrieve/update/destroy.
Authenticated users can read all records, including nested student email addresses.
Only owners and staff may change or delete requests. This shared list is for lab use.

The server assigns the student and defaults to PENDING. Role comes from superuser
status, then the Lecturer group, with Student as the fallback. Filter by appending
?status=APPROVED to the list URL. Equal or reversed dates return 400, including
when a PATCH changes only one date.
