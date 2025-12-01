// Landing page login modal handling
document.addEventListener('DOMContentLoaded', function() {
    const modal = document.getElementById('login-modal');
    const openBtns = [document.getElementById('get-started-btn'), document.getElementById('demo-btn')];
    const closeBtn = document.querySelector('.close-button');
    const form = document.getElementById('email-login-form');
    const emailInput = document.getElementById('email-input');

    function openModal() {
        modal.style.display = 'block';
    }

    function closeModal() {
        modal.style.display = 'none';
    }

    openBtns.forEach(btn => {
        if (btn) btn.addEventListener('click', openModal);
    });

    if (closeBtn) closeBtn.addEventListener('click', closeModal);

    window.addEventListener('click', function(e) {
        if (e.target === modal) closeModal();
    });

    // Handle form submission
    if (form) {
        form.addEventListener('submit', async function(e) {
            e.preventDefault();
            const email = emailInput.value && emailInput.value.trim();
            if (!email) {
                alert('Please enter your email');
                return;
            }

            try {
                const res = await fetch('/api/v1/auth/email/verify', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ email })
                });

                if (!res.ok) {
                    const err = await res.json().catch(() => ({}));
                    alert(err.detail || 'Login failed');
                    return;
                }

                const data = await res.json();
                // Save token and user info locally
                localStorage.setItem('auth_token', data.access_token);
                localStorage.setItem('user_id', data.user_id);
                localStorage.setItem('wallet_address', data.wallet_address || '0x0');

                // Redirect to dashboard
                window.location.href = '/dashboard';

            } catch (error) {
                console.error('Login error', error);
                alert('Unable to login right now. Please try again later.');
            }
        });
    }
});