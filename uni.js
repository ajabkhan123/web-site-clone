// Slideshow functionality
const slides = document.querySelectorAll('.slide');
let activeSlide = 0;

function showNextSlide() {
    slides[activeSlide].classList.remove('active');
    activeSlide = (activeSlide + 1) % slides.length;
    slides[activeSlide].classList.add('active');
}

setInterval(showNextSlide, 5000);

// Social media links
const socialMediaLinks = document.querySelectorAll('.social-media a');

socialMediaLinks.forEach((link) => {
    link.addEventListener('mouseover', () => {
        link.style.opacity = '0.8';
    });
    link.addEventListener('mouseout', () => {
        link.style.opacity = '1';
    });
});

// Navigation links
const navLinks = document.querySelectorAll('nav a');

navLinks.forEach((link) => {
    link.addEventListener('click', (e) => {
        e.preventDefault();
        // Add functionality for each link
    });
});