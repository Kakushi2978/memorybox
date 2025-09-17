// Password strength indicator
function checkPasswordStrength() {
    const password = document.getElementById('password').value;
    const strengthBar = document.getElementById('password-strength-bar');
    const strengthText = document.getElementById('password-strength-text');
    
    // Reset
    strengthBar.style.width = '0%';
    strengthBar.style.backgroundColor = '#ddd';
    strengthText.textContent = '';
    
    if (password.length === 0) return;
    
    // Calculate strength
    let strength = 0;
    
    // Length check
    if (password.length >= 8) strength += 20;
    
    // Lowercase check
    if (password.match(/[a-z]/)) strength += 20;
    
    // Uppercase check
    if (password.match(/[A-Z]/)) strength += 20;
    
    // Number check
    if (password.match(/[0-9]/)) strength += 20;
    
    // Special character check
    if (password.match(/[^A-Za-z0-9]/)) strength += 20;
    
    // Update UI
    strengthBar.style.width = strength + '%';
    
    if (strength < 40) {
        strengthBar.style.backgroundColor = '#dc3545'; // Red
        strengthText.textContent = 'Weak password';
        strengthText.style.color = '#dc3545';
    } else if (strength < 80) {
        strengthBar.style.backgroundColor = '#ffc107'; // Yellow
        strengthText.textContent = 'Medium password';
        strengthText.style.color = '#ffc107';
    } else {
        strengthBar.style.backgroundColor = '#28a745'; // Green
        strengthText.textContent = 'Strong password';
        strengthText.style.color = '#28a745';
    }
}

// Password match checker
function checkPasswordMatch() {
    const password = document.getElementById('password').value;
    const confirmPassword = document.getElementById('confirm_password').value;
    const message = document.getElementById('confirm-password-message');
    
    if (confirmPassword.length === 0) {
        message.textContent = '';
        return;
    }
    
    if (password === confirmPassword) {
        message.textContent = 'Passwords match';
        message.style.color = '#28a745';
    } else {
        message.textContent = 'Passwords do not match';
        message.style.color = '#dc3545';
    }
}

// Form validation
function validateForm() {
    const password = document.getElementById('password').value;
    const confirmPassword = document.getElementById('confirm_password').value;
    
    if (password !== confirmPassword) {
        alert('Passwords do not match');
        return false;
    }
    
    return true;
}

// Populate countries dropdown
document.addEventListener('DOMContentLoaded', function() {
    const countrySelect = document.getElementById('country');
    
    if (!countrySelect) return;  // Fix for missing element error
    
    // List of countries (abbreviated for example)
    const countries = [
        'Afghanistan', 'Albania', 'Algeria', 'Andorra', 'Angola', 
        // ... add all countries here
        'United States', 'United Kingdom', 'Uruguay', 'Uzbekistan', 
        'Venezuela', 'Vietnam', 'Yemen', 'Zambia', 'Zimbabwe'
    ];
    
    countries.sort().forEach(country => {
        const option = document.createElement('option');
        option.value = country;
        option.textContent = country;
        countrySelect.appendChild(option);
    });
});
