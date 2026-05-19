from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin


db = SQLAlchemy()

                # ============================================
                #     USER MODEL (Base for all users)
                # ============================================

class User(UserMixin, db.Model):
    
    __tablename__ = 'user'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), nullable=False)  
    is_active = db.Column(db.Boolean, default=True)  
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    

    student = db.relationship('Student', backref='user', uselist=False, cascade='all, delete-orphan')
    company = db.relationship('Company', backref='user', uselist=False, cascade='all, delete-orphan')
    
    def set_password(self, password):
        
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):

        ## Verifying password against stored hash.

        return check_password_hash(self.password_hash, password)
    
    def __repr__(self):
        return f'<User {self.email}>'


                # ============================================
                #             STUDENT MODEL
                # ============================================

class Student(db.Model):
    
    __tablename__ = 'student'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    
    ## Personal Details

    name = db.Column(db.String(100), nullable=False)
    roll_number = db.Column(db.String(20), unique=True, nullable=False)
    phone = db.Column(db.String(15))
    
    ## Academic Details

    branch = db.Column(db.String(50))  # CSE, ECE, etc.
    cgpa = db.Column(db.Float)
    year_of_passing = db.Column(db.Integer)
    
    ## Profile

    skills = db.Column(db.Text)  
    resume_path = db.Column(db.String(255))  
    

    applications = db.relationship('Application', backref='student', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Student {self.name}>'


                # ============================================
                #           COMPANY MODEL
                # ============================================


class Company(db.Model):
    
    __tablename__ = 'company'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    
    ## Company Details

    name = db.Column(db.String(100), nullable=False)
    website = db.Column(db.String(200))
    description = db.Column(db.Text)
    industry = db.Column(db.String(50))  
    
    ## HR Contact

    hr_name = db.Column(db.String(100))
    hr_email = db.Column(db.String(120))
    hr_phone = db.Column(db.String(15))
    
    ## Status - Admin controls this.

    approval_status = db.Column(db.String(20), default='pending')  
    
    
    placement_drives = db.relationship('PlacementDrive', backref='company', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Company {self.name}>'


                # ============================================
                #         PLACEMENT DRIVE MODEL
                # ============================================

class PlacementDrive(db.Model):
    
    __tablename__ = 'placement_drive'
    
    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey('company.id'), nullable=False)
    
    ## Job Details

    job_title = db.Column(db.String(100), nullable=False)
    job_description = db.Column(db.Text, nullable=False)
    job_type = db.Column(db.String(50))  
    
    ## Requirements

    eligibility_criteria = db.Column(db.Text)
    min_cgpa = db.Column(db.Float, default=0.0)
    allowed_branches = db.Column(db.String(200))  
    required_skills = db.Column(db.String(255))  ## Added for skills requirement
    
    ## Package & Location

    salary_package = db.Column(db.String(50))  
    location = db.Column(db.String(100))  ## Added for job location
    
    ## Timeline

    application_deadline = db.Column(db.Date)
    drive_date = db.Column(db.Date)
    
    ## Status - Admin approves/rejects

    status = db.Column(db.String(20), default='pending')  
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    
    applications = db.relationship('Application', backref='placement_drive', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<PlacementDrive {self.job_title}>'


            # ============================================
            #          APPLICATION MODEL
            # ============================================

class Application(db.Model):
    
    __tablename__ = 'application'
    
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'), nullable=False)
    drive_id = db.Column(db.Integer, db.ForeignKey('placement_drive.id'), nullable=False)
    
    ## Application Details

    applied_at = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(20), default='applied')  

    ## Company can add notes.

    remarks = db.Column(db.Text)
    
    ## Prevent duplicate applications - same student cannot apply twice to same drive.

    __table_args__ = (
        db.UniqueConstraint('student_id', 'drive_id', name='unique_application'),
    )
    
    def __repr__(self):
        return f'<Application Student:{self.student_id} Drive:{self.drive_id}>'


                # ============================================
                #          NAME ENTRY MODEL
                # ============================================

class NameEntry(db.Model):
    
    __tablename__ = 'name_entry'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<NameEntry {self.name}>'

