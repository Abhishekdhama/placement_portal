import os

basedir = os.path.abspath(os.path.dirname(__file__))

class Config:
    
    
    
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'hirehive-secret-key-change-in-production'
    
    ## SQLite database location - that stored in 'instance' folder

    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'sqlite:///' + os.path.join(basedir, 'instance', 'hirehive.db')
    
    
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    ## Upload folder for resumes

    UPLOAD_FOLDER = os.path.join(basedir, 'uploads', 'resumes')
    
    ## Max size of files for uploads (5 MB)

    MAX_CONTENT_LENGTH = 5 * 1024 * 1024  
    
    ## Allowed file extensions for resume upload

    ALLOWED_EXTENSIONS = {'pdf', 'doc', 'docx'}
