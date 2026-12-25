
# Client Lead Management System (Mini CRM)

## About the Project

The Client Lead Management System is a web-based application developed to manage client leads efficiently.

It allows an administrator to add, view, update, search, and delete client information. It also supports lead status tracking, notes, and follow-up dates.

## Features

- Admin Login
- Dashboard with Lead Summary
- Add New Leads
- View Client Details
- Edit Client Information
- Delete Leads
- Update Lead Status
- Search Leads by Name or Email
- Add Notes and Follow-up Dates
- SQLite Database
- Environment Variable Configuration

## Technologies Used

- Python
- Flask
- Flask-Login
- SQLite
- HTML
- CSS
- Jinja2
- python-dotenv

## Project Structure

FUTURE FS TASK 2/
│
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
├── .env
│
├── static/
│   └── style.css
│
└── templates/
    ├── login.html
    ├── dashboard.html
    ├── add_lead.html
    ├── lead_details.html
    └── edit_lead.html

## How to Run the Project

1. Clone the repository.
2. Create a virtual environment.
3. Install the required packages:

   pip install -r requirements.txt

4. Create a `.env` file with these variables:

   SECRET_KEY=your-secret-key
   ADMIN_USERNAME=your-username
   ADMIN_PASSWORD=your-password

5. Run the application:

   python app.py

6. Open the browser and visit:

   http://127.0.0.1:5000

## Database

SQLite is used to store client lead information and notes.

## Internship

Developed as part of the Future Interns Full Stack Web Development Internship.

Task 2 - Client Lead Management System (Mini CRM).

