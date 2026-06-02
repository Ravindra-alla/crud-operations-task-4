// Optional client-side enhancements for the CRUD dashboard

const buttons = document.querySelectorAll('.button, .action-button');
buttons.forEach(button => {
    button.addEventListener('mouseenter', () => {
        button.style.filter = 'brightness(1.05)';
    });
    button.addEventListener('mouseleave', () => {
        button.style.filter = 'brightness(1)';
    });
});

// Add a small fade-in animation to the page wrapper
window.addEventListener('DOMContentLoaded', () => {
    const wrapper = document.querySelector('.page-wrapper');
    if (wrapper) {
        wrapper.style.opacity = '0';
        wrapper.style.transition = 'opacity 0.8s ease';
        requestAnimationFrame(() => {
            wrapper.style.opacity = '1';
        });
    }
});
