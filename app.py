"""admin id: 1
admin password: 12345
all passwords for now: 12345
route: /details to check for the details during testing"""
"""TODO: determine how to seprate all this and make them into different files"""

from flask import Flask, request, redirect, url_for, render_template, flash
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__) #creating app
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///database.sqlite3" #points to the database file
db = SQLAlchemy() #creating the oject of database
db.init_app(app) #linking the app to the program
app.app_context().push() #telling the program that the database 
# app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False determine if i need to add this one

app.secret_key = "M@rshm@11ow:)"

#-------------------------------SCHEMA SETUP/TABLES----------------------------
"""TODO:
2. check the tables form the milestone doc which needs to be created
4. add the placement table if required.
add doc strings and comment for each class
add the comments for each class
make the passwords hash coded
learn about migrations
"""

class Admin(db.Model):
    __tablename__ = "admin"
    id = db.Column(db.Integer, primary_key=True, nullable=False)
    password = db.Column(db.String, nullable=False)
    
class Company(db.Model):
    __tablename__ = "company"
    id = db.Column(db.Integer, primary_key=True, nullable=False, autoincrement=True) #the ids should be integer
    name = db.Column(db.String, nullable=False) #company name
    hr = db.Column(db.String, nullable=False, unique=True) #to store hr contact, can teh hr contact be nullable?
    website = db.Column(db.String, nullable=False, unique=True) #company website, cna the website be nullable
    status = db.Column(db.String, nullable=False) #Approved/Pending 
    password = db.Column(db.String(50), nullable=False) #store the hashable pasword

    #defining relationship between company and drive
    drives = db.relationship("Drive", backref="company", lazy=True)
    #defining relationship between application and company
    applications = db.relationship("Application", backref="company", lazy=True)
 
#TODO: add the fileds for first name and last name
class Student(db.Model):
    __tablename__ = "student"
    id = db.Column(db.Integer, primary_key=True, nullable=False, autoincrement=True)  
    name = db.Column(db.String, nullable=False)
    contact = db.Column(db.String, nullable=False, unique=True)
    password = db.Column(db.String(50), nullable=False) 
    resume = db.Column(db.String(200), nullable=True)

    #defining relationship with applications one-many
    applications = db.relationship("Application", backref="student", lazy=True)
    
class Drive(db.Model):
    __tablename__ = "drive"
    id = db.Column(db.Integer, primary_key=True, nullable=False, autoincrement=True)
    company_id = db.Column(db.Integer, db.ForeignKey("company.id"), nullable=False)
    title = db.Column(db.String, nullable=False)
    criteria = db.Column(db.String, nullable=False)
    eligibility = db.Column(db.String, nullable=False)
    status = db.Column(db.String, nullable=False) #Pending/approved/closed
    #create another field for job name

    #relationship between drive and application one-many
    applications = db.relationship("Application", backref="drive", lazy=True)

class Application(db.Model):
    __tablename__ = "application"
    id = db.Column(db.Integer, primary_key = True, nullable=False)
    company_id = db.Column(db.Integer, db.ForeignKey("company.id")) 
    student_id = db.Column(db.Integer, db.ForeignKey("student.id")) 
    drive_id = db.Column(db.Integer, db.ForeignKey("drive.id")) 
    date = db.Column(db.DateTime, nullable=False)
    status = db.Column(db.String, nullable=False) #applied/shortlisted/selected/rejected

#create database and tables
with app.app_context():
    db.create_all()
    if not Admin.query.first(): 
        current_admin = Admin(id=1, password="12345")
        db.session.add(current_admin)
        db.session.commit()
        # dummy data
    if not Drive.query.first():
        drive1 = Drive( company_id=5, title="Auror", criteria="wise", 
              eligibility="Hogwarts student", status="pending" )
        # Drive( company_id=2, title="Slytherin Internship", criteria="Ambition, resourcefulness", 
        #       eligibility="Pure-blood preferred", status="Approved" )
        # Drive( company_id=3, title="Ravenclaw Research Drive", criteria="Wisdom, creativity", 
        #       eligibility="High academic record", status="Closed" )
        drive2 = Drive( company_id=4, title="Professor", criteria="patient", 
              eligibility="any wizard or witch", status="pending" )
        db.session.add(drive1)
        db.session.add(drive2)
        db.session.commit()
    #dummy applicatoins
    if not Application.query.first():
        app1 = Application(company_id=4, student_id=5, drive_id=2, date=datetime(2026, 3, 4, 16, 30), status="applied")
        app2 = Application(company_id=5, student_id=6, drive_id=1, date=datetime(2026, 3, 4, 16, 30), status="applied")
        db.session.add(app1)
        db.session.add(app2)
        db.session.commit()
    # DUMMY STUDENTS with RESUMES
if not Student.query.first():
    # Add resume field to Student model first!
    students_data = [
        (5, "Severus Snape", "1005", "12345", "/static/resumes/5.pdf"),
        (6, "Lord Voldemort", "1006", "12345", "/static/resumes/6.pdf"), 
        (7, "Draco Malfoy", "1007", "12345", "/static/resumes/7.pdf"),
        (8, "Rubeus Hagrid", "1008", "12345", "/static/resumes/8.pdf")
    ]
    
    for student_id, name, contact, password, resume in students_data:
        student = Student(
            id=student_id,
            name=name, 
            contact=contact,
            password=password,
            resume=resume  # NEW FIELD
        )
        db.session.add(student)
    
    db.session.commit()


#---------------------------ROUTES---------------------------------------------
#the hoome page, which is the registration and the login page
"""TODO:
add code to check the conditions for the password
if the company name is not unique ask otherwise
if the entered details are not correct add the code otherwise
handle the internal errors like if a contact is not unique then show the error accordingly
"""

@app.route("/")
def home_page():
    return redirect(url_for("login_page"))

@app.route("/login", methods=["GET", "POST"])
def login_page():
    if request.method == "GET":
        return render_template("login_page.html")
    elif request.method == "POST":
        id = request.form["id"]
        password = request.form["password"]
        role = request.form["role"]
        #TODO: check the login page for student
        if role == "student":
            student = Student.query.filter(Student.id == id).first()
            if student and student.password == password:
                return redirect(url_for("student_dashboard"))                
        elif role == "company":
            company = Company.query.filter(Company.id == id).first()
            if company and company.password == password:
                return redirect(url_for("company_dashboard", company_id=id))
        elif role == "admin":
            admin = Admin.query.filter(Admin.id == id).first()
            if admin and admin.password == password:
                return redirect(url_for("admin_dashboard"))
        print("wrong deatils entered")
        return redirect(url_for("login_page")) #show using java script or something else that wrong details were entered

@app.route("/register", methods=["GET"])
def registration_page():
        return render_template("registration_page.html")

@app.route("/register/company", methods=["POST", "GET"])
def register_company():
    if request.method == "GET":
        return render_template("company_registration.html")
    elif request.method == "POST":
        #store the data entered
        name=request.form["name"]
        hr = request.form["hr"]
        website=request.form["website"]
        password=request.form["password"]
        new_company = Company(name=name, hr=hr, website=website, status="pending", password=password)
        db.session.add(new_company)
        db.session.commit()

        #after registering redirect to the dashboard
        return redirect(url_for("company_dashboard", company_id=new_company.id))

@app.route("/register/student", methods=["POST", "GET"])
def register_student():
    if request.method == "GET":
        return render_template("student_registration.html")
    elif request.method == "POST":
        #store the data entered
        name = request.form["name"]
        contact = request.form["contact"]
        password = request.form["password"]

        new_student = Student(name=name, contact=contact, password=password)
        db.session.add(new_student)
        db.session.commit()

        #add the check here
        return redirect(url_for("student_dashboard"))

@app.route("/dashboard/student", methods=["POST", "GET"])
def student_dashboard():
    if request.method == "GET":
        return render_template("student_dashboard.html")
    elif request.method == "POST":
        #wirte down teh code accordingly here
        pass

#for testing purpose only, remove this later on
@app.route("/details")
def details_page():
    students = Student.query.all()
    companies = Company.query.all()
    drives = Drive.query.all()
    applications = Application.query.all()
    return render_template("all_details.html", students=students, companies=companies, drives=drives, applications=applications)

#-----------------ADMIN DASHBOARD----------------
"""TODO:
and security, that if the admin is not logged in then these urls cna't be accessed
"""

@app.route("/dashboard/admin")
def admin_dashboard():
    #this displays the stats
    students = Student.query.count()
    companies = Company.query.count()
    drives = Drive.query.count()
    applications = Application.query.count()

    return render_template("admin_dashboard.html", students=students, companies=companies, 
                           drives=drives, applications=applications)

@app.route("/admin/companies", methods=['POST', 'GET'])
def admin_companies():
    if request.method == 'POST':
        data = request.get_json()
        id = data['id']
        task = data['task']
        company = Company.query.get(id)
        
        if task == 'blacklist':
            db.session.delete(company)
            db.session.commit()
        elif task == 'approve':
            company.status = 'approved'
            db.session.commit()
        else:
            print("some error occured")


    companies = Company.query.all()
    return render_template("admin_companies.html", companies=companies)

@app.route("/admin/students", methods=['GET', 'POST'])
def admin_students():
    if request.method == 'POST':
        data = request.get_json()
        id = data['id']
        student = Student.query.get(id)
        db.session.delete(student)
        db.session.commit()
    students = Student.query.all()
    return render_template("admin_students.html", students=students)

@app.route("/admin/drives", methods=["POST", "GET"])
def admin_drives():
    if request.method == "POST":
        
        data = request.get_json()
        id = data['id']
        task = data['task']
        
        drive = Drive.query.get(id)
        if task == "mark":
            drive.status = "completed"
        elif task == "decline":
            db.session.delete(drive)
        elif task == "approve":
            drive.status = "approved"
        db.session.commit()
    
    drives = Drive.query.all()
    return render_template("admin_drives.html", drives=drives)

@app.route("/admin/applications")
def admin_applications():
    applications = Application.query.all()
    return render_template("admin_applications.html", applications=applications)

#------------------COMPANY DASHBOARD------------------
#remove post method
@app.route("/dashboard/company/<int:company_id>", methods=["POST", "GET"])
def company_dashboard(company_id):
    company = Company.query.get(company_id)
    if company is None:
        return redirect(url_for('login_page')) #try to display some message here
    
    if request.method == "GET":
        return render_template("company_dashboard.html", company=company)
    elif request.method == "POST":
        #write down the code accordingly here
        pass

@app.route("/dashboard/company/create_drive/<int:company_id>", methods=["POST", "GET"])
def company_create_drive(company_id):
    company = Company.query.get(company_id)
    if company is None:
        return redirect(url_for('login_page')) #try to display some message here
    
    if request.method == "GET":
        return render_template("company_create_drive.html", company=company)
    elif request.method == "POST":
        title = request.form["title"]
        criteria = request.form["criteria"]
        eligibility = request.form["eligibility"]
        new_drive = Drive(company_id=company_id, title=title, criteria=criteria, eligibility=eligibility, status="pending")
        db.session.add(new_drive)
        db.session.commit()

        flash("Drive created successfully")
        return redirect(url_for("company_dashboard", company_id=company.id))

@app.route("/dashboard/company/<int:company_id>/drive/<int:drive_id>", methods=["GET", "POST"])
#can't be space between int: company_id
def company_drive(company_id, drive_id):
    company = Company.query.get(company_id)
    drive = Drive.query.get(drive_id)
    if company is None:
        return redirect(url_for('login_page'))
    if drive is None:
        return redirect(url_for('company_dashboard', company_id=company_id))
    
    if request.method == "GET":
        return render_template("company_drive.html", company=company, drive=drive)
    elif request.method == "POST":
        data = request.get_json()
        new_status = data['status']
        drive.status = new_status
        db.session.commit()
        return {"message": "update sucessful"}
    
@app.route("/dashboard/company/<int:company_id>/drive/<int:drive_id>/application/<int:application_id>", methods=["GET", "POST"])
def company_application(company_id, drive_id, application_id):
    company = Company.query.get(company_id)
    drive = Drive.query.get(drive_id)
    application = Application.query.get(application_id)

    if company is None:
        return redirect(url_for('login_page'))
    elif drive is None:
        return redirect(url_for('company_dashboard', company_id=company_id))
    elif application is None:
        return redirect(url_for('company_drive', company_id=company_id, drive_id=drive_id))
    
    if request.method == "GET":
        return render_template("company_student_application.html", application=application, company=company, drive=drive)
    elif request.method == "POST":
        data = request.get_json()
        new_status = data['status']
        application.status = new_status
        db.session.commit()
        return {"message": "Status updated successfully"}

#TODO: create a route for applications
#------------------handling authentication and role based access---------------------
if __name__ == "__main__":
    app.run(debug=True)