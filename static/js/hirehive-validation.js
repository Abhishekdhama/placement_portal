// CGPA Validation (0-10 range)

function validateCGPA(input) {
    const value = parseFloat(input.value);

    // Find or create error message element

    let errorDiv = input.parentNode.querySelector('.invalid-feedback');
    if (!errorDiv) {
        errorDiv = document.createElement('div');
        errorDiv.className = 'invalid-feedback';
        input.parentNode.appendChild(errorDiv);
    }

    if (isNaN(value) || value < 0 || value > 10) {
        input.classList.add('is-invalid');
        input.classList.remove('is-valid');
        errorDiv.textContent = 'CGPA must be between 0 and 10';
        errorDiv.style.display = 'block';
        return false;
    } else {
        input.classList.add('is-valid');
        input.classList.remove('is-invalid');
        errorDiv.style.display = 'none';
        return true;
    }
}

// Phone Number Validation (Indian format)

function validatePhone(input) {
    const value = input.value;
    const pattern = /^[6-9]\d{9}$/; 

    let errorDiv = input.parentNode.querySelector('.invalid-feedback');
    if (!errorDiv) {
        errorDiv = document.createElement('div');
        errorDiv.className = 'invalid-feedback';
        input.parentNode.appendChild(errorDiv);
    }

    if (!pattern.test(value)) {
        input.classList.add('is-invalid');
        input.classList.remove('is-valid');
        errorDiv.textContent = 'Enter valid 10-digit mobile number';
        errorDiv.style.display = 'block';
        return false;
    } else {
        input.classList.add('is-valid');
        input.classList.remove('is-invalid');
        errorDiv.style.display = 'none';
        return true;
    }
}

// File Upload Validation

function validateResume(input) {
    const file = input.files[0];

    let errorDiv = input.parentNode.querySelector('.invalid-feedback');
    if (!errorDiv) {
        errorDiv = document.createElement('div');
        errorDiv.className = 'invalid-feedback';
        input.parentNode.appendChild(errorDiv);
    }

    const maxSize = 2 * 1024 * 1024;  // 2MB

    if (!file) {
        return true;  // Optional field
    }

    // Checking file type

    if (file.type !== 'application/pdf') {
        input.classList.add('is-invalid');
        input.value = ''; // Clear input
        errorDiv.textContent = 'Only PDF files are allowed';
        errorDiv.style.display = 'block';
        return false;
    }

    // Checking file size
    
    if (file.size > maxSize) {
        input.classList.add('is-invalid');
        input.value = ''; // Clear input
        errorDiv.textContent = 'File size must be less than 2MB';
        errorDiv.style.display = 'block';
        return false;
    }

    input.classList.add('is-valid');
    input.classList.remove('is-invalid');
    errorDiv.style.display = 'none';
    return true;
}

// Date Validation (must be a future date)

function validateDeadline(input) {
    const selectedDate = new Date(input.value);
    const today = new Date();
    today.setHours(0, 0, 0, 0);  // Resetting time to compare dates only

    let errorDiv = input.parentNode.querySelector('.invalid-feedback');
    if (!errorDiv) {
        errorDiv = document.createElement('div');
        errorDiv.className = 'invalid-feedback';
        input.parentNode.appendChild(errorDiv);
    }

    if (selectedDate <= today) {
        input.classList.add('is-invalid');
        input.classList.remove('is-valid');
        errorDiv.textContent = 'Deadline must be a future date';
        errorDiv.style.display = 'block';
        return false;
    } else {
        input.classList.add('is-valid');
        input.classList.remove('is-invalid');
        errorDiv.style.display = 'none';
        return true;
    }
}

// Form Submission Validation

document.addEventListener('DOMContentLoaded', function () {

    // CGPA Inputs

    const cgpaInput = document.getElementById('cgpa');
    if (cgpaInput) {
        cgpaInput.addEventListener('blur', function () {
            validateCGPA(this);
        });

        // Also validate on type for better UX

        cgpaInput.addEventListener('input', function () {
            if (this.classList.contains('is-invalid')) {
                validateCGPA(this);
            }
        });
    }

    // Phone Inputs

    const phoneInput = document.getElementById('phone');
    if (phoneInput) {
        phoneInput.addEventListener('blur', function () {
            validatePhone(this);
        });
    }

    // Resume/File Inputs

    const resumeInput = document.getElementById('resume');
    if (resumeInput) {
        resumeInput.addEventListener('change', function () {
            validateResume(this);
        });
    }

    // Date Loading Validation

    const deadlineInput = document.getElementById('application_deadline');
    if (deadlineInput) {
        deadlineInput.addEventListener('change', function () {
            validateDeadline(this);
        });
    }

    // Universal Form Submit Validation
    
    const forms = document.querySelectorAll('.needs-validation');
    Array.prototype.slice.call(forms).forEach(function (form) {
        form.addEventListener('submit', function (event) {
            if (!form.checkValidity()) {
                event.preventDefault();
                event.stopPropagation();
            }
            form.classList.add('was-validated');
        }, false);
    });
});
