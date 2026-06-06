"""admin id: 1
admin password: 12345
all passwords for now: 12345"""

from flask import Flask, request, redirect, url_for, render_template
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os

app = Flask(__name__) #creating app
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///database.sqlite3" #points to the database file
db = SQLAlchemy() #creating the oject of database
db.init_app(app) #linking the app to the program
app.app_context().push() #telling the program that the database 
# app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False determine if i need to add this one

#--------------------------------------SCHEMA SETUP/TABLES------------------------------------------
class Admin(db.Model):
    __tablename__ = "admin"
    id = db.Column(db.Integer, primary_key=True, nullable=False)
    password = db.Column(db.String, nullable=False)

#add job field
#add industry field
class Company(db.Model):
    __tablename__ = "company"
    id = db.Column(db.Integer, primary_key=True, nullable=False, autoincrement=True) #the ids should be integer
    name = db.Column(db.String, nullable=False) #company name
    hr = db.Column(db.String, nullable=False, unique=True) #to store hr contact, can teh hr contact be nullable?
    website = db.Column(db.String, nullable=False, unique=True) #company website, cna the website be nullable
    status = db.Column(db.String, nullable=False) #Approved/Pending/Declined 
    password = db.Column(db.String(50), nullable=False) #store the hashable pasword
    industry = db.Column(db.String(50), nullable=True) #resolve teh added field 

    #defining relationship between company and drive
    drives = db.relationship("Drive", backref="company", lazy=True)
    #defining relationship between application and company
    applications = db.relationship("Application", backref="company", lazy=True)
 
#TODO: add the fileds for first name and last name
class Student(db.Model):
    __tablename__ = "student"
    id = db.Column(db.Integer, primary_key=True, nullable=False, autoincrement=True)  
    contact = db.Column(db.String, nullable=False, unique=True)
    password = db.Column(db.String(50), nullable=False) 

    #profile fields
    name = db.Column(db.String, nullable=False)
    resume = db.Column(db.String(200), nullable=True)  # Path to resume file
    education = db.Column(db.String(200), nullable=True)
    skills = db.Column(db.String(200), nullable=True)

    #defining relationship with applications one-many
    applications = db.relationship("Application", backref="student", lazy=True)
    notifications = db.relationship("Notification", backref="student", lazy=True)
     
class Drive(db.Model):
    __tablename__ = "drive"
    id = db.Column(db.Integer, primary_key=True, nullable=False, autoincrement=True)
    company_id = db.Column(db.Integer, db.ForeignKey("company.id"), nullable=False)
    title = db.Column(db.String, nullable=False) #this is title of the job
    #this is the job name
    job = db.Column(db.String) #resolve the job field
    criteria = db.Column(db.String, nullable=False)
    eligibility = db.Column(db.String, nullable=False)
    salary = db.Column(db.String, nullable=True)
    details = db.Column(db.String, nullable=True)
    status = db.Column(db.String, nullable=False) #Pending/approved/closed/declined


    #relationship between drive and application one-many
    applications = db.relationship("Application", backref="drive", lazy=True)

class Application(db.Model):
    __tablename__ = "application"
    id = db.Column(db.Integer, primary_key = True, nullable=False)
    company_id = db.Column(db.Integer, db.ForeignKey("company.id")) #check the syntax
    student_id = db.Column(db.Integer, db.ForeignKey("student.id")) 
    drive_id = db.Column(db.Integer, db.ForeignKey("drive.id")) #check the suntax
    date = db.Column(db.DateTime, nullable=False)
    status = db.Column(db.String, nullable=False) #applied/shortlisted/selected/rejected

#[][][][][][][]
#implment the read part
class Notification(db.Model):
    __tablename__ = "notification"
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'))
    heading = db.Column(db.String(255))
    message = db.Column(db.String(255))
    timestamp = db.Column(db.DateTime, default=datetime) #check this one again
    read = db.Column(db.Boolean, default=False)

#create database and tables
with app.app_context():
    db.create_all()
    if not Admin.query.first(): 
        current_admin = Admin(id=1, password="12345")
        db.session.add(current_admin)
        db.session.commit()
    # dummy data
    if not Student.query.first():
        students = [
            Student(name="Harry Potter", contact="+44‑7001‑123456", password="12345",
                    education="Hogwarts School of Witchcraft and Wizardry", 
                    skills="Defense Against the Dark Arts, Leadership", 
                    resume=None),
            Student(name="Hermione Granger", contact="+44‑7002‑234567", password="12345",
                    education="Hogwarts School of Witchcraft and Wizardry", 
                    skills="Spell Research, Analytical Thinking", 
                    resume=None),
            Student(name="Ron Weasley", contact="+44‑7003‑345678", password="12345",
                    education="Hogwarts School of Witchcraft and Wizardry", 
                    skills="Teamwork, Tactical Support", 
                    resume=None),
            Student(name="Draco Malfoy", contact="+44‑7004‑456789", password="12345",
                    education="Hogwarts School of Witchcraft and Wizardry", 
                    skills="Potion Brewing, Strategic Thinking", 
                    resume=None),
            Student(name="Neville Longbottom", contact="+44‑7005‑567890", password="12345",
                    education="Hogwarts School of Witchcraft and Wizardry", 
                    skills="Herbology, Defensive Magic", 
                    resume=None),
            Student(name="Luna Lovegood", contact="+44‑7006‑678901", password="12345",
                    education="Hogwarts School of Witchcraft and Wizardry", 
                    skills="Charms, Creative Problem-Solving", 
                    resume=None)
        ]


        db.session.add_all(students)
        db.session.commit()

    if not Company.query.first():
        c1 = Company(
            name="Ministry of Magic",
            hr="hr@ministryofmagic.org",
            website="www.ministryofmagic.org",
            status="approved",
            password="12345",
            industry="Government"
        )
        c2 = Company(
            name="Hogwarts School of Witchcraft and Wizardry",
            hr="hr@hogwarts.edu.magic",
            website="www.hogwarts.edu.magic",
            status="approved",
            password="12345",
            industry="Education"
        )
        c3 = Company(
            name="Gringotts Wizarding Bank",
            hr="hr@gringottsbank.magic",
            website="www.gringottsbank.magic",
            status="approved",
            password="12345",
            industry="Finance"
        )
        c4 = Company(
            name="Daily Prophet",
            hr="hr@dailyprophet.news",
            website="www.dailyprophet.news",
            status="approved",
            password="12345",
            industry="Media"
        )

        db.session.add_all([c1, c2, c3, c4])
        db.session.commit()

    if not Drive.query.first():
        drives = [
            Drive(company_id=1, title="Auror", job="Dark Wizard Hunter",
                criteria="wise", eligibility="Hogwarts stu.", status="approved"),
            Drive(company_id=2, title="Professor", job="Defense Against the Dark Arts",
                criteria="patient", eligibility="Any wizard", status="approved"),
            Drive(company_id=3, title="Potion Master", job="Advanced Potion Brewing",
                criteria="meticulous", eligibility="Potions cert.", status="pending"),
            Drive(company_id=4, title="Spell Researcher", job="Experimental Magic Studies",
                criteria="innovative", eligibility="Charms NEWT", status="pending"),
        ]

        db.session.add_all(drives)
        db.session.commit()

    if not Application.query.first():
        # Only approved drives can have applications
        app1 = Application(company_id=1, student_id=1, drive_id=1,
                        date=datetime(2026, 3, 1, 10, 0), status="applied")
        app2 = Application(company_id=2, student_id=2, drive_id=2,
                        date=datetime(2026, 3, 2, 11, 30), status="applied")
        app3 = Application(company_id=1, student_id=3, drive_id=1,
                        date=datetime(2026, 3, 3, 9, 15), status="applied")
        app4 = Application(company_id=2, student_id=4, drive_id=2,
                        date=datetime(2026, 3, 4, 14, 20), status="applied")

        db.session.add_all([app1, app2, app3, app4])
        db.session.commit()
  
#---------------------------ROUTES---------------------------------------------
#the hoome page, which is the registration and the login page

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
                return redirect(url_for("student_dashboard", student_id=id))                
        elif role == "company":
            company = Company.query.filter(Company.id == id).first()
            if company and company.password == password:
                return redirect(url_for("company_dashboard", company_id=company.id))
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
        industry=request.form["industry"]
        new_company = Company(name=name, hr=hr, website=website, status="pending", password=password, industry=industry)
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
        password=request.form["password"]
        education=request.form["education"]
        skills=request.form["skills"]
        resume = request.files.get("resume")

        new_student = Student(name=name, contact=contact, password=password, education=education, skills=skills )
        
        db.session.add(new_student) 
        db.session.commit()
        
        if resume:
            file_path = f"static/resumes/{new_student.id}.pdf"
            resume.save(file_path)
            new_student.resume=file_path

        db.session.commit()

        #add the check here
        return redirect(url_for("student_dashboard", student_id = new_student.id))

#for testing purpose only, remove this later on
# @app.route("/details")
# def details_page():
#     students = Student.query.all()
#     companies = Company.query.all()
#     drives = Drive.query.all()
#     applications = Application.query.all()
#     return render_template("all_details.html", students=students, companies=companies, drives=drives, applications=applications)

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
            company.status = "declined"
            #makring the drives as declined
            #but if th edrive are declined then the student applicaitons should be refliected other wise as well
            for drive in company.drives:
                drive.status = 'declined'
                for application in drive.applications:
                        application.status = 'rejected'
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
        for application in student.applications:
            db.session.delete(application)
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
            drive.status = 'declined'
            for application in drive.applications:
                application.status = 'rejected'
        elif task == "approve":
            drive.status = "approved"
        db.session.commit()
    
    drives = Drive.query.all()
    return render_template("admin_drives.html", drives=drives)

@app.route("/admin/applications")
def admin_applications():
    applications = Application.query.all()
    return render_template("admin_applications.html", applications=applications)

#TODO: create a route for applications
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
        job = request.form["job"]
        criteria = request.form["criteria"]
        eligibility = request.form["eligibility"]
        salary = request.form['salary']
        details = request.form['details']
        new_drive = Drive(company_id=company_id, title=title, criteria=criteria, eligibility=eligibility, status="pending", job=job)
        db.session.add(new_drive)
        db.session.commit()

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
        if application.status != new_status:
            message = f"Status Update: Your application #{application.id} is now {new_status}"
            heading = f"{company.name}"
            notification = Notification(student_id=application.student.id, heading=heading, message=message, timestamp=datetime.now())
            db.session.add(notification)
            db.session.commit()
        application.status = new_status
        db.session.commit()
        return {"message": "Status updated successfully"}

#TODO: create a route for applications
#----------------------------STUDENT DASHBOARD-----------------------------
@app.route("/dashboard/student/<int:student_id>") #this page displays notifcaitoins or maybe stats or something, for now it shows just the dirves
@app.route("/dashboard/student/<int:student_id>/drives", methods=["POST", "GET"])
def student_dashboard(student_id):
    #this displays drives
    student = Student.query.get(student_id)
    drives = Drive.query.all()

    if student is None:
        return redirect(url_for('register_student'))
    
    if request.method == "GET":
        return render_template("student_drives.html", student=student, drives=drives)
    elif request.method == "POST":
        #wirte down the code accordingly here
        pass

@app.route("/dashboard/student/<int:student_id>/applications")
def student_applications(student_id):
    student = Student.query.get(student_id)
    applications = Application.query.filter_by(student_id=student_id).all()

    if student is None:
        return redirect(url_for('student_login'))
    
    if request.method == "GET":
        return render_template("student_applications.html", student=student, applications=applications)
    else:
        pass

@app.route("/dashboard/student/<int:student_id>/application/<int:application_id>", methods=['GET', 'POST'])
def student_application(student_id, application_id):
    #to view the application
    student = Student.query.get(student_id)
    application = Application.query.get(application_id)

    if not student:
        return redirect(url_for('login_page'))
    
    if request.method == 'GET':
        return render_template("student_view_application.html", student=student, application=application)
        
@app.route("/dashboard/student/<int:student_id>/drive/<int:drive_id>/apply", methods=["GET", "POST"])
def student_apply(student_id, drive_id):
    student = Student.query.get(student_id)
    drive = Drive.query.get(drive_id)

    if not student:
        return redirect(url_for('login_page'))
    
    if request.method == 'GET':
            return render_template("student_apply.html", student=student, drive=drive)
    else:
        applied_at = datetime.now()
        new_application = Application(student_id=student_id, company_id=drive.company.id, drive_id=drive.id, status='applied', date=applied_at)
        db.session.add(new_application)
        db.session.commit()

        return redirect(url_for('student_application', student_id=student_id, application_id=new_application.id))

@app.route("/dashboard/student/<int:student_id>/profile", methods=["GET", "POST"])
def student_profile(student_id):
    student = Student.query.get(student_id)
    
    if not student:
        return redirect(url_for('login_page'))
    
    if request.method == 'GET':
        return render_template("student_profile.html", student=student)
    else:
        name = request.form.get("name")
        contact = request.form.get("contact")
        password = request.form.get("password")
        education = request.form.get("education")
        skills = request.form.get("skills")

        resume = request.files.get("resume")

        #committing other values
        student.name=name
        student.password=password
        student.contact=contact
        student.education=education
        student.skills=skills
        
        if resume:
            file_path = f"static/resumes/{student_id}.pdf"
            resume.save(file_path)
            student.resume=file_path

        db.session.commit()
        return render_template("student_profile.html", student=student)

@app.route("/dashboard/student/<int:student_id>/notifications")
def student_notifications(student_id):
    student = Student.query.get(student_id)
    notifications = student.notifications

    return render_template("student_notifications.html", student=student, notifications=notifications)

#------------------handling authentication and role based access---------------------
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)