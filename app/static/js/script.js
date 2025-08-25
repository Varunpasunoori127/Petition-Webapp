// static/js/script.js
document.addEventListener('DOMContentLoaded', function () {
    const csrfToken = document.querySelector('meta[name="csrf-token"]')?.getAttribute('content');

    // Cookie Consent Logic
    if (!localStorage.getItem('cookiesAccepted')) {
        document.getElementById('cookieConsent').style.display = 'flex';
    }

    const acceptCookies = document.getElementById('acceptCookies');
    if (acceptCookies) {
        acceptCookies.addEventListener('click', () => {
            localStorage.setItem('cookiesAccepted', true);
            document.getElementById('cookieConsent').style.display = 'none';
        });
    }

    // Petition Search Filter
    const searchBtn = document.getElementById('searchBtn');
    const searchInput = document.getElementById('searchInput');

    if (searchBtn && searchInput) {
        searchBtn.addEventListener('click', function () {
            const query = searchInput.value.toLowerCase();
            document.querySelectorAll('.petition-item').forEach(item => {
                const title = item.querySelector('h2').innerText.toLowerCase();
                item.style.display = title.includes(query) ? 'block' : 'none';
            });
        });
    }

    // Petition Sign Button (AJAX)
    document.querySelectorAll('.sign-petition').forEach(button => {
        button.addEventListener('click', function () {
            const petitionId = this.dataset.petitionId;

            fetch(`/sign/${petitionId}`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': csrfToken,
                    'X-Requested-With': 'XMLHttpRequest'
                },
                credentials: 'same-origin'
            })
                .then(response => response.json())
                .then(data => {
                    if (data.success) {
                        const countEl = document.getElementById('signatureCount');
                        if (countEl) countEl.textContent = data.signatures;
                        this.textContent = 'Signed!';
                        this.classList.remove('btn-success');
                        this.classList.add('btn-secondary');
                        this.disabled = true;
                    } else {
                        alert(data.message);
                    }
                })
                .catch(err => {
                    console.error('Sign error:', err);
                    alert('Error signing petition.');
                });
        });
    });
});
