BLOOD DONOR FINDER SYSTEM

PROJECT OVERVIEW

Blood Donor Finder System is a web-based application developed using Python Flask and MySQL. It connects hospitals with suitable blood donors based on blood group and city, helping hospitals find available donors easily.

TECHNOLOGIES USED

Python
Flask
MySQL
HTML5
CSS3
JavaScript
Visual Studio Code

MAIN MODULES

1. ADMIN

Admin registration and login
View registered hospitals
View registered donors

2. HOSPITAL

Hospital registration and login
Search donors by blood group and city
View available donors
Create blood donation requests
View donor responses
Confirm donor responses
Manage donation history

3. DONOR

Donor registration
OTP-based login for demonstration
View donor profile
Manage donor availability
View available blood requests
Accept or reject donation requests
View responses
View donation history

KEY FEATURES

Role-based access for Admin, Hospital and Donor
Blood group-based donor search
City-based donor search
Donor availability management
Blood donation request management
Donor response tracking
Donation history management

DATABASE

MySQL is used to store application information, including donor details, hospital details, donation requests, donor responses and donation history.

INSTALLATION AND SETUP

1. Clone the repository:

git clone https://github.com/subathra-8408/Blood-Donor-Finder-System.git

2. Open the project folder:

cd Blood-Donor-Finder-System

3. Create a virtual environment:

python -m venv venv

4. Activate the virtual environment on Windows:

.\venv\Scripts\Activate

5. Install the required packages:

pip install Flask mysql-connector-python python-dotenv

6. Create a .env file in the project folder and configure your local database credentials:

DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=blood_donor_db
SECRET_KEY=your_secret_key

7. Configure the MySQL database and required tables.

8. Run the application:

python app.py

9. Open the application in your browser:

http://127.0.0.1:5000

IMPORTANT NOTE

Configure your own MySQL database credentials in the .env file.

Never upload .env or real database credentials to GitHub.

OTP is displayed in the VS Code terminal for demonstration purposes.

DEVELOPER

Subathra C

B.Tech Information Technology

PROJECT NAME

Blood Donor Finder System
Blood Donor Finder System
