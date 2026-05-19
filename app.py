from flask import Flask, render_template, redirect, url_for, session, request, flash, send_file, jsonify
from config import Config
from models import db, User, Student, Company, PlacementDrive, Application, NameEntry
from werkzeug.security import generate_password_hash
from werkzeug.utils import secure_filename
from functools import wraps
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
import os


def create_app():
    
    app = Flask(__name__)

    app.config.from_object(Config)
    db.init_app(app)
    
    # Initialize Flask-Login
    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = 'login'
    login_manager.login_message_category = 'info'

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    with app.app_context():
        
        ## Creating instance folder for SQLite database

        if not os.path.exists('instance'):
            os.makedirs('instance')
        
        ## Creating uploads folder for student resumes

        if not os.path.exists(app.config['UPLOAD_FOLDER']):
            os.makedirs(app.config['UPLOAD_FOLDER'])
        
        ## Creating all tables defined in models.py
       
        db.create_all()
        
        ## Creating default admin user

        create_admin_if_not_exists()
    
    ## Register all URL routes with the app

    register_routes(app)
    
    return app


def create_admin_if_not_exists():
    
    admin = User.query.filter_by(role='admin').first()
    
    if not admin:

        ## Creating new admin user

        admin = User(
            email='admin@hirehive.com',
            role='admin',
            is_active=True
        )
        ## Setting password using hashing 
        
        admin.set_password('admin!@#123')
        
        ## Adding to database session and committing
        
        db.session.add(admin)
        db.session.commit()
        print('Admin user created: admin@hirehive.com / admin!@#123')


def allowed_file(filename):
   
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in Config.ALLOWED_EXTENSIONS


# Custom login_required removed - utilizing Flask-Login's @login_required

def role_required(role):
   
    def decorator(f):
        @wraps(f)
        @login_required  # Using Flask-Login decorator
        def decorated_function(*args, **kwargs):
        
            # current_user is passed by Flask-Login
            if current_user.role != role:
                flash('You do not have permission to access this page.', 'danger')
                # Redirect based on actual role to avoid loops
                if current_user.role == 'admin':
                    return redirect(url_for('admin_dashboard'))
                elif current_user.role == 'company':
                    return redirect(url_for('company_dashboard'))
                elif current_user.role == 'student':
                    return redirect(url_for('student_dashboard'))
                return redirect(url_for('index'))
                
            return f(*args, **kwargs)
        return decorated_function
    return decorator


def register_routes(app):
   
    ## ==========================================
    ##              HOME ROUTE
    ## ==========================================
    
    @app.route('/')
    def index():
       
        return render_template('index.html')
    
    
    ## ==========================================
    ##          AUTHENTICATION ROUTES
    ## ==========================================

    
    @app.route('/login', methods=['GET', 'POST'])
    def login():
       
        
        ## If already logged in, redirect to dashboard

        if 'user_id' in session:
            return redirect(url_for('dashboard'))
        
        if request.method == 'POST':

            
            email = request.form.get('email')
            password = request.form.get('password')
            remember = True if request.form.get('remember_me') else False
            
            user = User.query.filter_by(email=email).first()
            
            if user and user.check_password(password):
                
                if not user.is_active:
                    flash('Your account has been deactivated. Contact admin.', 'danger')
                    return redirect(url_for('login'))
                
                if user.role == 'company':
                    # Access company via relationship
                    if user.company and user.company.approval_status != 'approved':
                        flash('Your company registration is pending approval.', 'warning')
                        return redirect(url_for('login'))
                
                login_user(user, remember=remember)
                
                flash(f'Welcome back!', 'success')
                
                # Handle next parameter
                next_page = request.args.get('next')
                if next_page:
                    return redirect(next_page)
                    
                return redirect(url_for('dashboard'))
            else:
                flash('Invalid email or password.', 'danger')
        
        return render_template('auth/login.html')
    
    
    @app.route('/logout')
    @login_required
    def logout():
        
        logout_user() # Flask-Login logout
        flash('You have been logged out successfully.', 'success')
        return redirect(url_for('index'))
    
    
    @app.route('/register/student', methods=['GET', 'POST'])
    def register_student():
        
        if current_user.is_authenticated:
            return redirect(url_for('dashboard'))
        
        if request.method == 'POST':
            email = request.form.get('email')
            password = request.form.get('password')
            
            ## Checking if email already exists.
            

            if User.query.filter_by(email=email).first():
                flash('Email already registered. Please login.', 'warning')
                return redirect(url_for('register_student'))
            
            ## Checking if roll number already exists.

            roll_number = request.form.get('roll_number')
            if Student.query.filter_by(roll_number=roll_number).first():
                flash('Roll number already registered.', 'warning')
                return redirect(url_for('register_student'))
            
            ## Creating user account

            user = User(email=email, role='student', is_active=True)
            user.set_password(password)
            db.session.add(user)
            

            db.session.flush()
            
            ## Handles resume upload.

            resume_path = None
            if 'resume' in request.files:
                file = request.files['resume']
                if file and file.filename and allowed_file(file.filename):
                    
                    filename = secure_filename(f"{roll_number}_{file.filename}")
                    file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                    resume_path = filename
            
            ## Creating student profile linked to user.

            student = Student(
                user_id=user.id,
                name=request.form.get('name'),
                roll_number=roll_number,
                phone=request.form.get('phone'),
                branch=request.form.get('branch'),
                cgpa=float(request.form.get('cgpa') or 0),
                year_of_passing=int(request.form.get('year_of_passing') or 0),
                skills=request.form.get('skills'),
                resume_path=resume_path
            )
            db.session.add(student)
            
            db.session.commit()
            
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('login'))
        
        return render_template('auth/register_student.html')
    
    
    @app.route('/register/company', methods=['GET', 'POST'])
    def register_company():
        
        
        if current_user.is_authenticated:
            return redirect(url_for('dashboard'))
        
        if request.method == 'POST':
            email = request.form.get('email')
            password = request.form.get('password')
            
            ## Checking if email already exists.

            if User.query.filter_by(email=email).first():
                flash('Email already registered. Please login.', 'warning')
                return redirect(url_for('register_company'))
            
            ## Creating user account.

            user = User(email=email, role='company', is_active=True)
            user.set_password(password)
            db.session.add(user)
            db.session.flush()
            
            
            company = Company(
                user_id=user.id,
                name=request.form.get('company_name'),
                industry=request.form.get('industry'),
                website=request.form.get('website'),
                description=request.form.get('description'),
                hr_name=request.form.get('hr_name'),
                hr_email=request.form.get('hr_email'),
                hr_phone=request.form.get('hr_phone'),
                approval_status='pending'
            )
            db.session.add(company)
            db.session.commit()
            
            flash('Registration submitted! Please wait for admin approval.', 'success')
            return redirect(url_for('login'))
        
        return render_template('auth/register_company.html')
    
    
    ## ==========================================
    ##           DASHBOARD REDIRECT
    ## ==========================================
    
    @app.route('/dashboard')
    @login_required
    def dashboard():
        
        # current_user is available because of @login_required

        if current_user.role == 'admin':
            return redirect(url_for('admin_dashboard'))
        elif current_user.role == 'company':
            return redirect(url_for('company_dashboard'))
        elif current_user.role == 'student':
            return redirect(url_for('student_dashboard'))
        
        return redirect(url_for('index'))
    
    
    ## ==========================================
    ##          ADMIN DASHBOARD ROUTES
    ## ==========================================
    
    @app.route('/admin/dashboard')
    @role_required('admin')
    def admin_dashboard():
        
        stats = {
            'total_companies': Company.query.count(),
            'pending_companies': Company.query.filter_by(approval_status='pending').count(),
            'total_students': Student.query.count(),
            'total_drives': PlacementDrive.query.count(),
            'total_applications': Application.query.count()
        }
        
        ## Getting pending items for quick view

        pending_companies = Company.query.filter_by(approval_status='pending').all()
        pending_drives = PlacementDrive.query.filter_by(status='pending').all()
        
        return render_template('admin/dashboard.html', 
                               stats=stats, 
                               pending_companies=pending_companies,
                               pending_drives=pending_drives)
    
    
    ## ==========================================
    ##          ADMIN - COMPANY MANAGEMENT
    ## ==========================================
    
    @app.route('/admin/companies')
    @role_required('admin')
    def admin_companies():
      
        
        search_query = request.args.get('search', '')
        status_filter = request.args.get('status', '')
        
        
        query = Company.query
        
        if search_query:
           
            query = query.filter(Company.name.ilike(f'%{search_query}%'))
        
        if status_filter:
            query = query.filter_by(approval_status=status_filter)
        
        companies = query.all()
        
        return render_template('admin/companies.html', 
                               companies=companies,
                               search_query=search_query,
                               status_filter=status_filter)
    
    
    @app.route('/admin/company/<int:company_id>')
    @role_required('admin')
    def admin_view_company(company_id):
    
        company = Company.query.get_or_404(company_id)
        return render_template('admin/view_company.html', company=company)
    
    
    @app.route('/admin/company/<int:company_id>/approve')
    @role_required('admin')
    def admin_approve_company(company_id):

        """Approve a company registration."""
        
        company = Company.query.get_or_404(company_id)
        company.approval_status = 'approved'
        db.session.commit()
        
        flash(f'Company "{company.name}" has been approved.', 'success')
        return redirect(url_for('admin_companies'))
    
    
    @app.route('/admin/company/<int:company_id>/reject')
    @role_required('admin')
    def admin_reject_company(company_id):

        """Reject a company registration."""
        
        company = Company.query.get_or_404(company_id)
        company.approval_status = 'rejected'
        db.session.commit()
        
        flash(f'Company "{company.name}" has been rejected.', 'info')
        return redirect(url_for('admin_companies'))
    
    
    @app.route('/admin/company/<int:company_id>/toggle-status')
    @role_required('admin')
    def admin_toggle_company_status(company_id):
       
        
        company = Company.query.get_or_404(company_id)
        user = company.user
        user.is_active = not user.is_active
        db.session.commit()
        
        status = 'activated' if user.is_active else 'blacklisted'
        flash(f'Company "{company.name}" has been {status}.', 'info')
        return redirect(url_for('admin_companies'))
    
    
    ## ==========================================
    ##          ADMIN - STUDENT MANAGEMENT
    ## ==========================================
    
    @app.route('/admin/students')
    @role_required('admin')
    def admin_students(): 

        """List all students with search and filter."""
        
        search_query = request.args.get('search', '')
        branch_filter = request.args.get('branch', '')
        
        query = Student.query
        
        if search_query:

            ## Search by name or roll number

            query = query.filter(
                db.or_(
                    Student.name.ilike(f'%{search_query}%'),
                    Student.roll_number.ilike(f'%{search_query}%')
                    
                )
            )
        
        if branch_filter:
            query = query.filter_by(branch=branch_filter)
        
        students = query.all()
        
        return render_template('admin/students.html', 
                               students=students,
                               search_query=search_query,
                               branch_filter=branch_filter)
    
    
    @app.route('/admin/student/<int:student_id>')
    @role_required('admin')
    def admin_view_student(student_id):

        """View single student details."""

        student = Student.query.get_or_404(student_id)
        return render_template('admin/view_student.html', student=student)
    
    
    @app.route('/admin/student/<int:student_id>/toggle-status')
    @role_required('admin')
    def admin_toggle_student_status(student_id):

        """Blacklist/Activate a student."""
        
        student = Student.query.get_or_404(student_id)
        user = student.user
        user.is_active = not user.is_active
        db.session.commit()
        
        status = 'activated' if user.is_active else 'blacklisted'
        flash(f'Student "{student.name}" has been {status}.', 'info')
        return redirect(url_for('admin_students'))
    
    
    ## ==========================================
    ##          ADMIN - DRIVE MANAGEMENT
    ## ==========================================
    
    @app.route('/admin/drives')
    @role_required('admin')
    def admin_drives():

        """List all the  placement drives."""
        
        search_query = request.args.get('search', '')
        status_filter = request.args.get('status', '')
        
        query = PlacementDrive.query
        
        if search_query:
            query = query.filter(PlacementDrive.job_title.ilike(f'%{search_query}%'))
        
        if status_filter:
            query = query.filter_by(status=status_filter)
        
        drives = query.all()
        
        return render_template('admin/drives.html', 
                               drives=drives,
                               search_query=search_query,
                               status_filter=status_filter)
    
    
    @app.route('/admin/drive/<int:drive_id>')
    @role_required('admin')
    def admin_view_drive(drive_id):

        """View single drive details."""

        drive = PlacementDrive.query.get_or_404(drive_id)
        return render_template('admin/view_drive.html', drive=drive)
    
    
    @app.route('/admin/drive/<int:drive_id>/approve')
    @role_required('admin')
    def admin_approve_drive(drive_id):

        """Approve a placement drive."""
        
        drive = PlacementDrive.query.get_or_404(drive_id)
        drive.status = 'approved'
        db.session.commit()
        
        flash(f'Drive "{drive.job_title}" has been approved.', 'success')
        return redirect(url_for('admin_drives'))
    
    
    @app.route('/admin/drive/<int:drive_id>/reject')
    @role_required('admin')
    def admin_reject_drive(drive_id):

        """Reject a placement drive."""
        
        drive = PlacementDrive.query.get_or_404(drive_id)
        drive.status = 'closed'
        db.session.commit()
        
        flash(f'Drive "{drive.job_title}" has been rejected.', 'info')
        return redirect(url_for('admin_drives'))
    
    
    ## ==========================================
    ##          ADMIN - APPLICATIONS VIEW
    ## ==========================================
    
    @app.route('/admin/applications')
    @role_required('admin')
    def admin_applications():

        """View all applications."""
        
        status_filter = request.args.get('status', '')
        
        query = Application.query
        
        if status_filter:
            query = query.filter_by(status=status_filter)
        
        ## Order by most recent first

        applications = query.order_by(Application.applied_at.desc()).all()
        
        return render_template('admin/applications.html', 
                               applications=applications,
                               status_filter=status_filter)
    
    
    ## ==========================================
    ##       ADMIN - CHART DATA APIS
    ## ==========================================

    @app.route('/admin/chart-data/applications-status')
    @role_required('admin')
    def admin_chart_applications_status():
        
        from sqlalchemy import func
        
        ## Aggregate applications by status
        
        status_counts = db.session.query(
            Application.status,
            func.count(Application.id).label('count')
        ).group_by(Application.status).all()
        
        data = {
            'labels': [status.title() for status, count in status_counts],
            'values': [count for status, count in status_counts],
            'colors': {
                'Applied': '#6c757d',      # Gray
                'Shortlisted': '#ffc107',  # Yellow
                'Selected': '#28a745',     # Green
                'Rejected': '#dc3545'      # Red
            }
        }
        return jsonify(data)


    @app.route('/admin/chart-data/placements-branch')
    @role_required('admin')
    def admin_chart_placements_branch():
        
        from sqlalchemy import func
        
        ## placements by branch
        
        branch_counts = db.session.query(
            Student.branch,
            func.count(Application.id).label('count')
        ).join(Application).filter(Application.status == 'selected').group_by(Student.branch).all()
        
        data = {
            'labels': [branch for branch, count in branch_counts if branch],
            'values': [count for branch, count in branch_counts if branch]
        }
        return jsonify(data)


    @app.route('/admin/chart-data/applications-monthly')
    @role_required('admin')
    def admin_chart_applications_monthly():
        
        from sqlalchemy import func
        import datetime
        
        ## applications by month (last 6 months)
        
        six_months_ago = datetime.datetime.now() - datetime.timedelta(days=180)
        
        monthly_counts = db.session.query(
            func.strftime('%Y-%m', Application.applied_at).label('month'),
            func.count(Application.id).label('count')
        ).filter(Application.applied_at >= six_months_ago)\
         .group_by('month')\
         .order_by('month')\
         .all()
        
        # Format month labels (e.g., "Jan 2025")

        labels = []
        for month_str, _ in monthly_counts:
            date_obj = datetime.datetime.strptime(month_str, '%Y-%m')
            labels.append(date_obj.strftime('%b %Y'))

        data = {
            'labels': labels,
            'values': [count for _, count in monthly_counts]
        }
        return jsonify(data)


    ## ==========================================
    ##       ADMIN - PLACEMENT REPORTS
    ## ==========================================
    
    @app.route('/admin/placement-reports')
    @role_required('admin')
    def admin_placement_reports():
       
        
        from sqlalchemy import func
        
        ## Overall Statistics

        total_students = Student.query.count()
        total_applications = Application.query.count()
        total_placed = Application.query.filter_by(status='selected').count()
        placement_percentage = round((total_placed / total_students * 100), 2) if total_students > 0 else 0
        
        ## Branch-wise Statistics

        branch_stats = db.session.query(
            Student.branch,
            func.count(Student.id).label('total_students'),
            func.count(Application.id).filter(Application.status == 'selected').label('placed')
        ).outerjoin(Application, Student.id == Application.student_id)\
         .group_by(Student.branch)\
         .all()
        
        ## Calculate placement percentage for each branch

        branch_data = []
        for branch, total, placed in branch_stats:
            if branch:  # Skip if branch is None.
                percentage = round((placed / total * 100), 2) if total > 0 else 0
                branch_data.append({
                    'branch': branch,
                    'total': total,
                    'placed': placed,
                    'percentage': percentage
                })
        
        ## Company-wise Hiring Statistics

        company_stats = db.session.query(
            Company.name,
            func.count(Application.id).filter(Application.status == 'selected').label('hired')
        ).join(PlacementDrive, Company.id == PlacementDrive.company_id)\
         .join(Application, PlacementDrive.id == Application.drive_id)\
         .filter(Application.status == 'selected')\
         .group_by(Company.name)\
         .order_by(func.count(Application.id).desc())\
         .all()
        
        company_data = [{'name': name, 'hired': hired} for name, hired in company_stats]
        
        ## Recent Placements (last 10)

        recent_placements = Application.query\
            .filter_by(status='selected')\
            .order_by(Application.applied_at.desc())\
            .limit(10)\
            .all()
        
        stats = {
            'total_students': total_students,
            'total_applications': total_applications,
            'total_placed': total_placed,
            'placement_percentage': placement_percentage
        }
        
        return render_template('admin/placement_reports.html',
                               stats=stats,
                               branch_data=branch_data,
                               company_data=company_data,
                               recent_placements=recent_placements)
    
    
    ## ==========================================
    ##          COMPANY DASHBOARD & ROUTES
    ## ==========================================
    
    @app.route('/company/dashboard')
    @role_required('company')
    def company_dashboard():
        
        user = current_user
        company = user.company
        
        ## Calculate statistics

        total_drives = len(company.placement_drives)
        pending_drives = sum(1 for d in company.placement_drives if d.status == 'pending')
        
        ## Count the  total applications across all the drives

        total_applications = sum(len(d.applications) for d in company.placement_drives)
        selected_students = sum(
            len([a for a in d.applications if a.status == 'selected'])
            for d in company.placement_drives
        )
        
        stats = {
            'total_drives': total_drives,
            'pending_drives': pending_drives,
            'total_applications': total_applications,
            'selected_students': selected_students
        }
        
        ## Get the  recent drives

        drives = company.placement_drives[:5]
        
        return render_template('company/dashboard.html', 
                               company=company,
                               stats=stats,
                               drives=drives)
    
    
    ## ==========================================
    ##          COMPANY - DRIVE MANAGEMENT
    ## ==========================================
    
    @app.route('/company/drives')
    @role_required('company')
    def company_drives():

        """List all the  drives for this company."""
        
        user = current_user
        company = user.company
        
        status_filter = request.args.get('status', '')
        
        drives = company.placement_drives
        
        ## Filter by the status if provided

        if status_filter:
            drives = [d for d in drives if d.status == status_filter]
        
        return render_template('company/drives.html', 
                               drives=drives,
                               status_filter=status_filter)
    
    
    @app.route('/company/drive/create', methods=['GET', 'POST'])
    @role_required('company')
    def company_create_drive():
       
        if request.method == 'POST':
            user = current_user
            company = user.company
            
            ## Parse the  deadline date

            deadline_str = request.form.get('application_deadline')
            deadline = None
            if deadline_str:
                from datetime import datetime
                deadline = datetime.strptime(deadline_str, '%Y-%m-%d')
            
            ## Create the new drives

            drive = PlacementDrive(
                company_id=company.id,
                job_title=request.form.get('job_title'),
                job_description=request.form.get('description'),  
                salary_package=request.form.get('salary_package'),
                location=request.form.get('location'),
                required_skills=request.form.get('required_skills'),
                eligibility_criteria=request.form.get('eligibility_criteria'),
                min_cgpa=float(request.form.get('min_cgpa')) if request.form.get('min_cgpa') else None,
                application_deadline=deadline,
                status='pending'  
            )
            
            db.session.add(drive)
            db.session.commit()
            
            flash('Placement drive created! Waiting for admin approval.', 'success')
            return redirect(url_for('company_drives'))
        
        return render_template('company/create_drive.html')
    
    
    @app.route('/company/drive/<int:drive_id>')
    @role_required('company')
    def company_view_drive(drive_id):

        """View single drive with the applications."""
        
        drive = PlacementDrive.query.get_or_404(drive_id)
        
        ## Verify this drive belongs to the logged-in company

        user = current_user
        if drive.company_id != user.company.id:
            flash('You do not have permission to view this drive.', 'danger')
            return redirect(url_for('company_dashboard'))
        
        return render_template('company/view_drive.html', drive=drive)
    
    
    @app.route('/company/drive/<int:drive_id>/edit', methods=['GET', 'POST'])
    @role_required('company')
    def company_edit_drive(drive_id):

        """Edit an existing drive."""
        
        drive = PlacementDrive.query.get_or_404(drive_id)
        
        ## Verify the ownership

        user = current_user
        if drive.company_id != user.company.id:
            flash('You do not have permission to edit this drive.', 'danger')
            return redirect(url_for('company_dashboard'))
        
        if request.method == 'POST':

            ## Parse deadline

            deadline_str = request.form.get('application_deadline')
            deadline = None
            if deadline_str:
                from datetime import datetime
                deadline = datetime.strptime(deadline_str, '%Y-%m-%d')
            
            ## Update drive fields

            drive.job_title = request.form.get('job_title')
            drive.job_description = request.form.get('description')  
            drive.salary_package = request.form.get('salary_package')
            drive.location = request.form.get('location')
            drive.required_skills = request.form.get('required_skills')
            drive.eligibility_criteria = request.form.get('e ligibility_criteria')
            drive.min_cgpa = float(request.form.get('min_cgpa')) if request.form.get('min_cgpa') else None
            drive.application_deadline = deadline
            
            db.session.commit()
            
            flash('Drive updated successfully!', 'success')
            return redirect(url_for('company_view_drive', drive_id=drive.id))
        
        return render_template('company/edit_drive.html', drive=drive)
    
    
    @app.route('/company/drive/<int:drive_id>/delete')
    @role_required('company')
    def company_delete_drive(drive_id):

        """Delete a drive."""
        
        drive = PlacementDrive.query.get_or_404(drive_id)
        
        ## Verify the ownership

        user = current_user
        if drive.company_id != user.company.id:
            flash('You do not have permission to delete this drive.', 'danger')
            return redirect(url_for('company_dashboard'))
        
        db.session.delete(drive)
        db.session.commit()
        
        flash('Drive deleted successfully.', 'info')
        return redirect(url_for('company_drives'))
    
    
    ## ==========================================
    ##        COMPANY - APPLICATION MANAGEMENT
    ## ==========================================
    
    @app.route('/company/applicant/<int:application_id>')
    @role_required('company')
    def company_view_applicant(application_id):

        """View applicant profile."""
        
        application = Application.query.get_or_404(application_id)
        
        ## Verify this application is for the company's drive

        user = current_user
        if application.placement_drive.company_id != user.company.id:
            flash('You do not have permission to view this application.', 'danger')
            return redirect(url_for('company_dashboard'))
        
        return render_template('company/view_applicant.html', application=application)
    
    
    @app.route('/company/application/<int:application_id>/update/<status>')
    @role_required('company')
    def company_update_application(application_id, status):
        
        
        application = Application.query.get_or_404(application_id)
        
        ## Verify the ownership

        user = current_user
        if application.placement_drive.company_id != user.company.id:
            flash('You do not have permission to update this application.', 'danger')
            return redirect(url_for('company_dashboard'))
        
        ## Validate the status

        valid_statuses = ['applied', 'shortlisted', 'selected', 'rejected']
        if status not in valid_statuses:
            flash('Invalid status.', 'danger')
            return redirect(url_for('company_view_drive', drive_id=application.placement_drive.id))
        
        application.status = status
        db.session.commit()
        
        flash(f'Application status updated to {status}.', 'success')
        return redirect(url_for('company_view_drive', drive_id=application.placement_drive.id))

    
    ## ==========================================
    ##       COMPANY - CHART DATA APIS
    ## ==========================================

    @app.route('/company/chart-data/drive-applications')
    @role_required('company')
    def company_chart_drive_applications():
        
        from sqlalchemy import func
        
        user = current_user
        
        ## Aggregate applications per drive for this company
        
        drive_counts = db.session.query(
            PlacementDrive.job_title,
            func.count(Application.id).label('count')
        ).join(Application).filter(PlacementDrive.company_id == user.company.id)\
         .group_by(PlacementDrive.id).all()
        
        data = {
            'labels': [title for title, count in drive_counts],
            'values': [count for title, count in drive_counts]
        }
        return jsonify(data)


    @app.route('/company/chart-data/selection-funnel')
    @role_required('company')
    def company_chart_selection_funnel():
        
        from sqlalchemy import func
        
        user = current_user
        
        ## Get counts for each status for this company's drives
        
        status_counts = db.session.query(
            Application.status,
            func.count(Application.id).label('count')
        ).join(PlacementDrive).filter(PlacementDrive.company_id == user.company.id)\
         .group_by(Application.status).all()
        
        # Initialize with 0
        funnel_data = {
            'Applied': 0,
            'Shortlisted': 0,
            'Selected': 0,
            'Rejected': 0
        }
        
        for status, count in status_counts:
            if status == 'applied': funnel_data['Applied'] = count
            elif status == 'shortlisted': funnel_data['Shortlisted'] = count
            elif status == 'selected': funnel_data['Selected'] = count
            elif status == 'rejected': funnel_data['Rejected'] = count
            
        data = {
            'labels': ['Applied', 'Shortlisted', 'Selected', 'Rejected'],
            'values': [
                funnel_data['Applied'], 
                funnel_data['Shortlisted'], 
                funnel_data['Selected'], 
                funnel_data['Rejected']
            ],
            'colors': ['#6c757d', '#ffc107', '#28a745', '#dc3545']
        }
        return jsonify(data)


    @app.route('/company/profile')
    @role_required('company')
    def company_profile():
        
        """View company profile."""
        
        user = current_user
        company = user.company
        
        return render_template('company/profile.html', company=company)
    
    
    ## ==========================================
    ##          STUDENT DASHBOARD & ROUTES
    ## ==========================================
    
    ## ==========================================
    ##       STUDENT - CHART DATA APIS
    ## ==========================================

    @app.route('/student/chart-data/my-applications')
    @role_required('student')
    def student_chart_my_applications():
        
        from sqlalchemy import func
        
        user = current_user
        
        ## Aggregate student's applications by status
        
        status_counts = db.session.query(
            Application.status,
            func.count(Application.id).label('count')
        ).filter(Application.student_id == user.student.id)\
         .group_by(Application.status).all()
        
        data = {
            'labels': [status.title() for status, count in status_counts],
            'values': [count for status, count in status_counts],
            'colors': {
                'Applied': '#6c757d',      # Gray
                'Shortlisted': '#ffc107',  # Yellow
                'Selected': '#28a745',     # Green
                'Rejected': '#dc3545'      # Red
            }
        }
        return jsonify(data)


    @app.route('/student/dashboard')
    @role_required('student')
    def student_dashboard():
        
        from datetime import datetime
        
        user = current_user
        student = user.student
        
        ## Get the approved drives with active deadlines

        today = datetime.now().date()
        available_drives = PlacementDrive.query.filter_by(status='approved').all()
        
        ## Filter the drives where deadline hasn't passed

        available_drives = [
            d for d in available_drives 
            if not d.application_deadline or d.application_deadline >= today
        ]
        
        ## Get student's applications

        my_applications = student.applications
        
        ## Get IDs of drives already applied to

        applied_drive_ids = [app.drive_id for app in my_applications]
        
        ## Calculate statistics

        stats = {
            'total_drives': len(available_drives),
            'my_applications': len(my_applications),
            'shortlisted': sum(1 for app in my_applications if app.status == 'shortlisted'),
            'selected': sum(1 for app in my_applications if app.status == 'selected')
        }
        
        return render_template('student/dashboard.html',
                               student=student,
                               stats=stats,
                               available_drives=available_drives,
                               my_applications=my_applications,
                               applied_drive_ids=applied_drive_ids,
                               today=today)
    
    
    @app.route('/student/drives')
    @role_required('student')
    def student_all_drives():

        """List all the approved drives with search."""
        
        from datetime import datetime
        
        user = current_user
        student = user.student
        
        search_query = request.args.get('search', '')
        
       
        
        today = datetime.now().date()
        query = PlacementDrive.query.filter_by(status='approved')
        
        ## Search by company name or job title

        if search_query:
            query = query.join(Company).filter(
                db.or_(
                    PlacementDrive.job_title.ilike(f'%{search_query}%'),
                    Company.name.ilike(f'%{search_query}%')
                )
            )
        
        drives = query.all()
        
        ## Filter active drives

        drives = [
            d for d in drives 
            if not d.application_deadline or d.application_deadline >= today
        ]
        
       
        applied_drive_ids = [app.drive_id for app in student.applications]
        
        return render_template('student/all_drives.html',
                               drives=drives,
                               search_query=search_query,
                               applied_drive_ids=applied_drive_ids)
    
    
    @app.route('/student/drive/<int:drive_id>')
    @role_required('student')
    def student_view_drive(drive_id):

        """View single drive with apply option."""
        
        from datetime import datetime
        
        drive = PlacementDrive.query.get_or_404(drive_id)
        
        user = current_user
        student = user.student
        
        ## Check if already applied

        already_applied = Application.query.filter_by(
            student_id=student.id,
            drive_id=drive.id
        ).first() is not None
        
        ## Check if deadline passed

        today = datetime.now().date()
        deadline_passed = False
        if drive.application_deadline:
            deadline_passed = drive.application_deadline < today
        
        return render_template('student/view_drive.html',
                               drive=drive,
                               student=student,
                               already_applied=already_applied,
                               deadline_passed=deadline_passed)
    
    
    @app.route('/student/drive/<int:drive_id>/apply', methods=['POST'])
    @role_required('student')
    def student_apply(drive_id):
       
        
        from datetime import datetime
        
        drive = PlacementDrive.query.get_or_404(drive_id)
        
        user = current_user
        student = user.student
        
        ## Validate: Check if resume is uploaded.

        if not student.resume_path:
            flash('Please upload your resume before applying.', 'warning')
            return redirect(url_for('student_profile'))
        
        ## Validate: Check if already applied

        existing_application = Application.query.filter_by(
            student_id=student.id,
            drive_id=drive.id
        ).first()
        
        if existing_application:
            flash('You have already applied for this drive.', 'info')
            return redirect(url_for('student_view_drive', drive_id=drive.id))
        
        ## Validate: Check deadline

        today = datetime.now().date()
        if drive.application_deadline and drive.application_deadline < today:
            flash('Application deadline has passed.', 'danger')
            return redirect(url_for('student_view_drive', drive_id=drive.id))
        
        

        application = Application(
            student_id=student.id,
            drive_id=drive.id,
            status='applied'
        )
        
        db.session.add(application)
        db.session.commit()
        
        flash(f'Successfully applied for {drive.job_title} at {drive.company.name}!', 'success')
        return redirect(url_for('student_my_applications'))
    
    
    @app.route('/student/applications')
    @role_required('student')
    def student_my_applications():

        """View all student's applications."""
        
        user = current_user
        student = user.student
        
        status_filter = request.args.get('status', '')
        
        applications = student.applications
        
        ## Filter by status

        if status_filter:
            applications = [app for app in applications if app.status == status_filter]
        
        return render_template('student/my_applications.html',
                               applications=applications,
                               status_filter=status_filter)
    
    
    @app.route('/student/profile', methods=['GET', 'POST'])
    @role_required('student')
    def student_profile():
       
        
        user = current_user
        student = user.student
        
        if request.method == 'POST':

            ## Update the student fields

            student.name = request.form.get('name')
            student.roll_number = request.form.get('roll_number')
            student.phone = request.form.get('phone')
            student.branch = request.form.get('branch')
            student.cgpa = float(request.form.get('cgpa')) if request.form.get('cgpa') else None
            student.year_of_passing = int(request.form.get('year_of_passing')) if request.form.get('year_of_passing') else None
            student.skills = request.form.get('skills')
            
            ## Handle resume upload

            resume = request.files.get('resume')
            if resume and resume.filename:
                from werkzeug.utils import secure_filename
                import os
                
                filename = secure_filename(resume.filename)
                
                ## Add timestamp to filename to make it unique

                from datetime import datetime
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                filename = f"{student.roll_number}_{timestamp}_{filename}"
                
                
                resume_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                resume.save(resume_path)
                
                ## Update the student record

                student.resume_path = filename
            
            db.session.commit()
            
            flash('Profile updated successfully!', 'success')
            return redirect(url_for('student_dashboard'))
        
        return render_template('student/profile.html', student=student)



    ## ==========================================
    ##           RESUME DOWNLOAD ROUTE
    ## ==========================================
    
    @app.route('/download/resume/<filename>')
    @login_required
    def download_resume(filename):
      
        
        try:
            # Construct the full file path

            file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            
            # Check if file exists

            if not os.path.exists(file_path):
                flash('Resume file not found.', 'danger')
                return redirect(request.referrer or url_for('dashboard'))
            
            # Send file to display inline in browser

            return send_file(
                file_path,
                as_attachment=False,  
            )
        except Exception as e:
            flash('Error viewing resume.', 'danger')
            return redirect(request.referrer or url_for('dashboard'))



    ## ==========================================
    ##           ERROR HANDLERS
    ## ==========================================

    ## ==========================================
    ##          ADD NAME ROUTE
    ## ==========================================

    @app.route('/add-name', methods=['GET', 'POST'])
    def add_name():
        """Simple form to enter a name and store it in the database."""

        if request.method == 'POST':
            name = request.form.get('name')

            if not name or not name.strip():
                flash('Please enter a valid name.', 'danger')
                return redirect(url_for('add_name'))

            ## Creating a new NameEntry and saving to database
            entry = NameEntry(name=name.strip())
            db.session.add(entry)
            db.session.commit()

            flash(f'Name "{name.strip()}" has been saved successfully!', 'success')
            return redirect(url_for('add_name'))

        ## Fetch all stored names to display on the page
        names = NameEntry.query.order_by(NameEntry.created_at.desc()).all()
        return render_template('add_name.html', names=names)


    @app.errorhandler(404)
    def page_not_found(e):
        return render_template('404.html'), 404


## ==========================================
##           APP INITIALIZATION
## ==========================================


app = create_app()

if __name__ == '__main__':
    app.run(debug=True)

