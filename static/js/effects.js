// анимация при скролле
const animItems = document.querySelectorAll('.scroll-anim');
window.addEventListener('scroll', function () {
    animItems.forEach(function (item) {
        if (item.getBoundingClientRect().top < window.innerHeight - 50) {
            item.classList.add('visible');
        }
    });
});

// rкарточки с объемом при наведении
document.querySelectorAll('.card3d').forEach(function (card) {
    card.addEventListener('mousemove', function (e) {
        const r = card.getBoundingClientRect();
        const x = (e.clientX - r.left) / r.width - 0.5;
        const y = (e.clientY - r.top) / r.height - 0.5;
        card.style.transform = 'rotateY(' + x * 15 + 'deg) rotateX(' + y * -15 + 'deg)';
    });
    card.addEventListener('mouseleave', function () {
        card.style.transform = '';
    });
});