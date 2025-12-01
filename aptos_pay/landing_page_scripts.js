// Dashboard functionality for Aptos Pay

document.addEventListener('DOMContentLoaded', function() {
    const authToken = localStorage.getItem('auth_token');
    const userId = localStorage.getItem('user_id');
    const walletAddress = localStorage.getItem('wallet_address');

    // Check if user is logged in
    if (!authToken) {
        alert('Please login first');
        window.location.href = 'landing_page.html';
        return;
    }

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
            loadUserProfile();
        });
    }

    // Switch back to transactions view
    if (backButton) {
        backButton.addEventListener('click', function() {
            profileView.style.display = 'none';
            transactionsView.style.display = 'block';
        });
    }

    // Load initial data
    loadWalletBalance();
    loadTransactions();
    updateWalletAddress();

    // Copy address functionality
    const copyButton = document.querySelector('.copy-button');
    const addressValue = document.querySelector('.address-value span');
    
    if (copyButton) {
        copyButton.addEventListener('click', function() {
            navigator.clipboard.writeText(addressValue.textContent).then(() => {
                const originalHTML = copyButton.innerHTML;
                copyButton.innerHTML = '<i class="fas fa-check"></i>';
                copyButton.style.color = 'var(--positive)';
                
                setTimeout(() => {
                    copyButton.innerHTML = originalHTML;
                    copyButton.style.color = '';
                }, 2000);
            });
        });
    }
    
    // Form submission handling
    const transferForm = document.querySelector('.transfer-form');
    
    if (transferForm) {
        transferForm.addEventListener('submit', async function(e) {
            e.preventDefault();
            
            const recipient = document.getElementById('recipient').value;
            const amount = document.getElementById('amount').value;
            const note = document.getElementById('note').value;
            
            if (!recipient || !amount) {
                alert('Please fill in all required fields');
                return;
            }
            
            try {
                // Simulate API call to backend
                const response = await fetch('http://localhost:8000/api/v1/transactions/send', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'Authorization': `Bearer ${authToken}`
                    },
                    body: JSON.stringify({
                        recipient: recipient,
                        amount: parseFloat(amount),
                        note: note
                    })
                });
                
                if (response.ok) {
                    alert(`Payment of $${amount} to ${recipient} has been submitted!`);
                    transferForm.reset();
                    
                    // Reload balance and transactions
                    loadWalletBalance();
                    loadTransactions();
                } else {
                    alert('Payment failed. Please try again.');
                }
            } catch (error) {
                console.error('Payment error:', error);
                alert('Payment service temporarily unavailable.');
            }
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
                    // Show actual values
                    loadWalletBalance();
                    eyeIcon.classList.remove('fa-eye-slash');
                    eyeIcon.classList.add('fa-eye');
                } else {
                    // Hide values
                    amount.textContent = '******';
                    balanceSubtexts.forEach(subtext => {
                        subtext.textContent = '*** ***';
                    });
                    eyeIcon.classList.remove('fa-eye');
                    eyeIcon.classList.add('fa-eye-slash');
                }
            });
        });
    }
    
    // Currency selector functionality
    const currencySelector = document.querySelector('.currency-selector');
    
    if (currencySelector) {
        currencySelector.addEventListener('click', function() {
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

    // API Functions
    async function loadWalletBalance() {
        try {
            const response = await fetch('http://localhost:8000/api/v1/wallet/balance', {
                headers: {
                    'Authorization': `Bearer ${authToken}`
                }
            });
            
            if (response.ok) {
                const data = await response.json();
                
                // Update balance displays
                const balanceAmounts = document.querySelectorAll('.balance-amount');
                const balanceSubtexts = document.querySelectorAll('.balance-subtext');
                
                if (balanceAmounts[0]) {
                    balanceAmounts[0].textContent = `$ ${data.balance_usd.toFixed(2)}`;
                    balanceSubtexts[0].textContent = `APT ${data.balance_apt.toFixed(2)} ≈ $ ${data.balance_usd.toFixed(2)}`;
                }
                
                if (balanceAmounts[1]) {
                    balanceAmounts[1].textContent = `$ ${data.balance_usd.toFixed(2)}`;
                    balanceSubtexts[1].textContent = 'Ready to use';
                }
                
                // Mock rewards (10% of balance)
                if (balanceAmounts[2]) {
                    const rewards = data.balance_usd * 0.1;
                    balanceAmounts[2].textContent = `$ ${rewards.toFixed(2)}`;
                    balanceSubtexts[2].textContent = `PAT ${rewards.toFixed(2)}`;
                }
            }
        } catch (error) {
            console.error('Error loading balance:', error);
        }
    }

    async function loadTransactions() {
        try {
            const response = await fetch('http://localhost:8000/api/v1/transactions', {
                headers: {
                    'Authorization': `Bearer ${authToken}`
                }
            });
            
            const transactionList = document.querySelector('.transaction-list');
            
            if (response.ok) {
                const data = await response.json();
                
                if (data.transactions && data.transactions.length > 0) {
                    transactionList.innerHTML = '';
                    
                    data.transactions.forEach(tx => {
                        const transactionItem = createTransactionElement(tx);
                        transactionList.appendChild(transactionItem);
                    });
                } else {
                    transactionList.innerHTML = '<p class="no-transactions">No transactions</p>';
                }
            } else {
                transactionList.innerHTML = '<p class="no-transactions">No transactions</p>';
            }
        } catch (error) {
            console.error('Error loading transactions:', error);
            document.querySelector('.transaction-list').innerHTML = '<p class="no-transactions">No transactions</p>';
        }
    }

    function createTransactionElement(tx) {
        const transactionItem = document.createElement('div');
        transactionItem.className = 'transaction-item';
        
        const isSent = tx.transaction_type === 'send';
        const iconClass = isSent ? 'sent' : 'received';
        const amountClass = isSent ? 'negative' : 'positive';
        const amountPrefix = isSent ? '-' : '+';
        
        transactionItem.innerHTML = `
            <div class="transaction-icon ${iconClass}">
                <i class="fas fa-${isSent ? 'arrow-up' : 'arrow-down'}"></i>
            </div>
            <div class="transaction-details">
                <div class="transaction-title">${tx.note || (isSent ? 'Sent Payment' : 'Received Payment')}</div>
                <div class="transaction-date">${new Date(tx.created_at).toLocaleDateString()}</div>
            </div>
            <div class="transaction-amount ${amountClass}">
                ${amountPrefix}$${tx.amount_usd}
            </div>
        `;
        
        return transactionItem;
    }

    async function loadUserProfile() {
        try {
            const response = await fetch('http://localhost:8000/api/v1/user/profile', {
                headers: {
                    'Authorization': `Bearer ${authToken}`
                }
            });
            
            if (response.ok) {
                const user = await response.json();
                
                // Update profile view
                const profileDetails = document.querySelector('.profile-details');
                if (profileDetails) {
                    profileDetails.innerHTML = `
                        <h1>${user.full_name || 'User'}</h1>
                        <p>Email: ${user.email}</p>
                        <p>Wallet: ${user.wallet_address}</p>
                        <p>Member since: ${new Date().getFullYear()}</p>
                    `;
                }
            }
        } catch (error) {
            console.error('Error loading profile:', error);
        }
    }

    function updateWalletAddress() {
        if (walletAddress && addressValue) {
            addressValue.textContent = walletAddress;
        }
    }
    
    // Simulate loading state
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