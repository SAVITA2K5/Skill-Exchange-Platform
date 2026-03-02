document.addEventListener('DOMContentLoaded', () => {
    'use strict';

    // 1. Bootstrap 5 Form Validation Logic
    const forms = document.querySelectorAll('.needs-validation');
    Array.from(forms).forEach(form => {
        form.addEventListener('submit', event => {
            if (!form.checkValidity()) {
                event.preventDefault();
                event.stopPropagation();
            }
            form.classList.add('was-validated');
        }, false);
    });

    // 2. Add subtle animations to cards on scroll
    const observerOptions = {
        threshold: 0.1,
        rootMargin: "0px 0px -50px 0px"
    };

    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('animate-in');
                observer.unobserve(entry.target);
            }
        });
    }, observerOptions);

    const animateElements = document.querySelectorAll('.skill-card, .feature-card, .card');
    animateElements.forEach(el => observer.observe(el));

    // 3. Dynamic search placeholder animation (Optional)
    const searchInput = document.querySelector('.search-form-container input');
    if (searchInput) {
        const placeholders = [
            "Search for 'Python'...",
            "Search for 'Graphic Design'...",
            "Search for 'Spanish'...",
            "Search for 'Calculus'..."
        ];
        let currentIdx = 0;

        setInterval(() => {
            searchInput.setAttribute('placeholder', placeholders[currentIdx]);
            currentIdx = (currentIdx + 1) % placeholders.length;
        }, 4000);
    }

    // 4. Smooth scroll for internal links
    const scrollLinks = document.querySelectorAll('a[href^="#"]');
    scrollLinks.forEach(link => {
        link.addEventListener('click', function (e) {
            e.preventDefault();
            const targetId = this.getAttribute('href');
            if (targetId === '#') return;
            const targetElement = document.querySelector(targetId);
            if (targetElement) {
                window.scrollTo({
                    top: targetElement.offsetTop - 80,
                    behavior: 'smooth'
                });
            }
        });
    });

    // 5. Dismiss Flash Messages automatically after 5 seconds
    const alerts = document.querySelectorAll('.alert-dismissible');
    alerts.forEach(alert => {
        setTimeout(() => {
            const bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        }, 5000);
    });
});
