// Dashboard functionality for Aptos Pay

document.addEventListener('DOMContentLoaded', function() {
    // View switching functionality
    const profileToggle = document.getElementById('profile-toggle');
    const backButton = document.getElementById('back-to-transactions');
    const transactionsView = document.getElementById('transactions-view');
    const profileView = document.getElementById('profile-view');

    // Switch to profile view
    if (profileToggle) {
        profileToggle.addEventListener('click', function() {
            transactionsView.style.display = 'none';
            profileView.style.display = 'block';
        });
    }

    // Switch back to transactions view
    if (backButton) {
        backButton.addEventListener('click', function() {
            profileView.style.display = 'none';
            transactionsView.style.display = 'block';
        });
    }

    // Copy address functionality
    const copyButton = document.querySelector('.copy-button');
    const addressValue = document.querySelector('.address-value span');
    
    if (copyButton) {
        copyButton.addEventListener('click', function() {
            // Create a temporary textarea to copy the text
            const tempTextArea = document.createElement('textarea');
            tempTextArea.value = addressValue.textContent;
            document.body.appendChild(tempTextArea);
            tempTextArea.select();
            document.execCommand('copy');
            document.body.removeChild(tempTextArea);
            
            // Provide visual feedback
            const originalHTML = copyButton.innerHTML;
            copyButton.innerHTML = '<i class="fas fa-check"></i>';
            copyButton.style.color = 'var(--positive)';
            
            setTimeout(() => {
                copyButton.innerHTML = originalHTML;
                copyButton.style.color = '';
            }, 2000);
        });
    }
    
    // Form submission handling
    const transferForm = document.querySelector('.transfer-form');
    
    if (transferForm) {
        transferForm.addEventListener('submit', function(e) {
            e.preventDefault();
            
            const recipient = document.getElementById('recipient').value;
            const amount = document.getElementById('amount').value;
            const note = document.getElementById('note').value;
            
            // Basic validation
            if (!recipient || !amount) {
                alert('Please fill in all required fields');
                return;
            }
            
            // In a real application, this would connect to the Aptos blockchain
            // For demo purposes, we'll just show a success message
            alert(`Payment of $${amount} to ${recipient} has been submitted!`);
            
            // Reset form
            transferForm.reset();
        });
    }
    
    // Toggle balance visibility
    const eyeIcon = document.querySelector('.balance-header .fa-eye');
    
    if (eyeIcon) {
        eyeIcon.addEventListener('click', function() {
            const balanceAmounts = document.querySelectorAll('.balance-amount');
            const balanceSubtexts = document.querySelectorAll('.balance-subtext');
            
            balanceAmounts.forEach(amount => {
                if (amount.textContent.includes('*')) {
                    // Show actual values (in a real app, this would fetch from secure storage)
                    if (amount === balanceAmounts[0]) {
                        amount.textContent = '$2,458.90';
                        balanceSubtexts[0].textContent = 'APT 15.72 ≈ $2,458.90';
                    } else if (amount === balanceAmounts[1]) {
                        amount.textContent = '$1,892.50';
                        balanceSubtexts[1].textContent = 'Ready to use';
                    } else {
                        amount.textContent = '$45.80';
                        balanceSubtexts[2].textContent = 'PAT 120.5';
                    }
                    eyeIcon.classList.remove('fa-eye-slash');
                    eyeIcon.classList.add('fa-eye');
                } else {
                    // Hide values
                    amount.textContent = '******';
                    if (amount === balanceAmounts[0]) {
                        balanceSubtexts[0].textContent = '*** ***';
                    } else if (amount === balanceAmounts[1]) {
                        balanceSubtexts[1].textContent = '*** ***';
                    } else {
                        balanceSubtexts[2].textContent = '*** ***';
                    }
                    eyeIcon.classList.remove('fa-eye');
                    eyeIcon.classList.add('fa-eye-slash');
                }
            });
        });
    }
    
    // Currency selector functionality (basic implementation)
    const currencySelector = document.querySelector('.currency-selector');
    
    if (currencySelector) {
        currencySelector.addEventListener('click', function() {
            // In a real app, this would show a dropdown with currency options
            alert('Currency selection would appear here');
        });
    }

    // Edit profile button functionality
    const editProfileButton = document.querySelector('.edit-profile-button');
    
    if (editProfileButton) {
        editProfileButton.addEventListener('click', function() {
            alert('Edit profile functionality would open here');
        });
    }
    
    // Simulate loading state for demo purposes
    const simulateLoading = () => {
        const mainContent = document.querySelector('.dashboard-main');
        mainContent.style.opacity = '0.7';
        
        setTimeout(() => {
            mainContent.style.opacity = '1';
        }, 800);
    };
    
    // Simulate initial loading
    setTimeout(simulateLoading, 500);
});