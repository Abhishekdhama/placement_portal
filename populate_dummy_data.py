"""
Populate database with dummy data for testing the Placement Reports
this script  is create to test students, companies, drives, and applications

"""

from app import create_app
from models import db, User, Student, Company, PlacementDrive, Application
from datetime import datetime, timedelta

app = create_app()

with app.app_context():
    print("Starting to populate dummy data...\n")
    
    # ==========================================
    # 1. CREATE STUDENTS
    # ==========================================

    print("Creating students...")
    
    students_data = [
        {'name': 'Rahul Sharma', 'email': 'rahul@student.com', 'roll': 'CS001', 'branch': 'CSE', 'cgpa': 8.5},
        {'name': 'Priya Patel', 'email': 'priya@student.com', 'roll': 'CS002', 'branch': 'CSE', 'cgpa': 9.2},
        {'name': 'Amit Kumar', 'email': 'amit@student.com', 'roll': 'CS003', 'branch': 'CSE', 'cgpa': 7.8},
        {'name': 'Sneha Reddy', 'email': 'sneha@student.com', 'roll': 'EC001', 'branch': 'ECE', 'cgpa': 8.7},
        {'name': 'Vikram Singh', 'email': 'vikram@student.com', 'roll': 'EC002', 'branch': 'ECE', 'cgpa': 8.2},
        {'name': 'Ananya Das', 'email': 'ananya@student.com', 'roll': 'ME001', 'branch': 'Mechanical', 'cgpa': 7.5},
        {'name': 'Rohan Verma', 'email': 'rohan@student.com', 'roll': 'ME002', 'branch': 'Mechanical', 'cgpa': 8.0},
    ]
    
    created_students = []
    for s_data in students_data:

        # Check if student already exists

        existing = User.query.filter_by(email=s_data['email']).first()
        if existing:
            print(f"   Student {s_data['name']} already exists, skipping...")
            created_students.append(existing.student)
            continue
            
        user = User(email=s_data['email'], role='student')
        user.set_password('password123')
        db.session.add(user)
        db.session.flush()
        
        student = Student(
            user_id=user.id,
            name=s_data['name'],
            roll_number=s_data['roll'],
            branch=s_data['branch'],
            cgpa=s_data['cgpa'],
            phone='9876543210',
            year_of_passing=2026,
            skills='Python, Java, SQL, Communication',
            resume_path='dummy_resume.pdf'
        )
        db.session.add(student)
        created_students.append(student)
        print(f" Created student: {s_data['name']} ({s_data['branch']})")
    
    db.session.commit()
    

    # ==========================================
    # 2. CREATE COMPANIES
    # ==========================================


    print("\n Creating companies...")
    
    companies_data = [
        {'name': 'TechCorp India', 'email': 'hr@techcorp.com', 'industry': 'IT Services', 'website': 'techcorp.com'},
        {'name': 'DataSoft Solutions', 'email': 'careers@datasoft.com', 'industry': 'Software', 'website': 'datasoft.com'},
        {'name': 'InnovateTech', 'email': 'jobs@innovate.com', 'industry': 'Product', 'website': 'innovatetech.com'},
    ]
    
    created_companies = []
    for c_data in companies_data:

        # Check if company already exists

        existing = User.query.filter_by(email=c_data['email']).first()
        if existing:
            print(f" Company {c_data['name']} already exists, skipping...")
            created_companies.append(existing.company)
            continue
            
        user = User(email=c_data['email'], role='company')
        user.set_password('company123')
        db.session.add(user)
        db.session.flush()
        
        company = Company(
            user_id=user.id,
            name=c_data['name'],
            website=c_data['website'],
            industry=c_data['industry'],
            description=f"Leading company in {c_data['industry']}",
            hr_name='HR Manager',
            hr_email=c_data['email'],
            hr_phone='9999888877',
            approval_status='approved'  
        )
        db.session.add(company)
        created_companies.append(company)
        print(f" Created company: {c_data['name']} (Approved)")
    
    db.session.commit()

    
    # ==========================================
    # 3. CREATE PLACEMENT DRIVES
    # ==========================================


    print("\n Creating placement drives...")
    
    drives_data = [
        {
            'company_idx': 0, 
            'title': 'Software Engineer',
            'desc': 'Full-stack development role',
            'package': '12 LPA',
            'location': 'Bangalore',
            'skills': 'Python, React, SQL',
            'min_cgpa': 7.5
        },
        {
            'company_idx': 0,
            'title': 'Data Analyst',
            'desc': 'Analyze business data',
            'package': '8 LPA',
            'location': 'Hyderabad',
            'skills': 'SQL, Excel, Python',
            'min_cgpa': 7.0
        },
        {
            'company_idx': 1,
            'title': 'Backend Developer',
            'desc': 'Node.js and database development',
            'package': '15 LPA',
            'location': 'Mumbai',
            'skills': 'Node.js, MongoDB, AWS',
            'min_cgpa': 8.0
        },
        {
            'company_idx': 2,
            'title': 'Full Stack Developer',
            'desc': 'Work on cutting-edge products',
            'package': '18 LPA',
            'location': 'Pune',
            'skills': 'React, Node.js, Docker',
            'min_cgpa': 8.5
        },
    ]
    
    created_drives = []
    for d_data in drives_data:
        company = created_companies[d_data['company_idx']]
        
        drive = PlacementDrive(
            company_id=company.id,
            job_title=d_data['title'],
            job_description=d_data['desc'],
            salary_package=d_data['package'],
            location=d_data['location'],
            required_skills=d_data['skills'],
            min_cgpa=d_data['min_cgpa'],
            eligibility_criteria='Good communication, problem-solving',
            application_deadline=(datetime.now() + timedelta(days=30)).date(),
            status='approved'  # ( auto approved for testing  the application )
        )
        db.session.add(drive)
        created_drives.append(drive)
        print(f" Created drive: {d_data['title']} at {company.name}")

    db.session.commit()
    
    # ==========================================
    # 4. CREATE APPLICATIONS
    # ==========================================


    print("\n Creating applications...")
    
    # Application mapping: (student_idx, drive_idx, status)

    applications_data = [
        (0, 0, 'selected'),   # Rahul -> Software Engineer (SELECTED)
        (1, 0, 'shortlisted'), # Priya -> Software Engineer
        (1, 3, 'selected'),   # Priya -> Full Stack Developer (SELECTED)
        (2, 0, 'applied'),     # Amit -> Software Engineer
        (2, 1, 'rejected'),    # Amit -> Data Analyst
        (3, 2, 'selected'),   # Sneha -> Backend Developer (SELECTED)
        (4, 1, 'shortlisted'), # Vikram -> Data Analyst
        (4, 2, 'applied'),     # Vikram -> Backend Developer
        (5, 1, 'selected'),   # Ananya -> Data Analyst (SELECTED)
        (6, 0, 'applied'),     # Rohan -> Software Engineer
    ]
    
    for student_idx, drive_idx, status in applications_data:
        student = created_students[student_idx]
        drive = created_drives[drive_idx]
        
        # Check if application already exists

        existing = Application.query.filter_by(
            student_id=student.id,
            drive_id=drive.id
        ).first()
        
        if existing:
            print(f"  Application already exists, skipping...")
            continue
        
        application = Application(
            student_id=student.id,
            drive_id=drive.id,
            status=status,
            applied_at=datetime.now() - timedelta(days=10)
        )
        db.session.add(application)
        
        status_emoji = '✅' if status == 'selected' else '📋'
        print(f"  {status_emoji} {student.name} → {drive.job_title} ({status})")
    
    db.session.commit()
    

    # ==========================================
    #               SUMMARY
    # ==========================================


    print("\n" + "="*50)
    print("Dummy data populated successfully!")
    print("="*50)
    print(f"\n📊 Summary:")
    print(f"  • Students: {len(created_students)}")
    print(f"  • Companies: {len(created_companies)}")
    print(f"  • Placement Drives: {len(created_drives)}")
    print(f"  • Applications: {len(applications_data)}")
    print(f"  • Students Placed: {sum(1 for _, _, status in applications_data if status == 'selected')}")
    
    print(f"\n Test Credentials:")
    print(f"  Admin:   admin@hirehive.com / admin!@#123")
    print(f"  Student: rahul@student.com / password123")
    print(f"  Company: hr@techcorp.com / company123")
    
   
