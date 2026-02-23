from flask import Flask, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__) #creating app
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///database.sqlite3" #points to the database file
db = SQLAlchemy() #creating the oject of database
db.init_app(app) #linking the app to the program
app.app_context().push() #telling the program that the database 
# app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False determine if i need to add this one


#----------------SCHEMA SETUP/TABLES------------------
"""TODO:
2. check the tables form the milestone doc which needs to be created
4. add the placement table if required.
5. make a default admin
"""
class Admin(db.Model):
    __tablename__ = "admin"
    id = db.Column(db.Integer, primary_key=True, nullable=False)
    password = db.Column(db.String, nullable=False)
    
class Company(db.Model):
    __tablename__ = "company"
    id = db.Column(db.Integer, primary_key=True, nullable=False, autoincrement=True) #should this id be string or integer
    name = db.Column(db.String, nullable=False) #company name
    hr = db.Column(db.String, nullable=False, unique=True) #to store hr contact
    website = db.Column(db.String, nullable=False, unique=True) #company website
    status = db.Column(db.String, nullable=False) #Approved/Declined
    password = db.Column(db.String(50), nullable=False) #to store the password

    #defining relationship between company and drive
    drives = db.relationship("Drive", backref="company", lazy=True)

class Student(db.Model):
    __tablename__ = "student"
    id = db.Column(db.Integer, primary_key=True, nullable=False, autoincrement=True)  
    name = db.Column(db.String, nullable=False)
    contact = db.Column(db.Integer, nullable=False, unique=True)
    password = db.Column(db.String(50), nullable=False) 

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

#create database and tables
with app.app_context():
    db.create_all()


if __name__ == "__main__":
    app.run()