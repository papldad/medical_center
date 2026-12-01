// ротация баннеров
const banner = document.querySelector('.banner');
if (banner) {
    const imgs = banner.querySelectorAll('img');
    const interval = parseInt(banner.dataset.interval) * 1000 || 5000;
    let current = 0;
    let timer = null;

    function show(i) {
        imgs[current].style.display = 'none';
        current = i;
        imgs[current].style.display = 'block';
    }

    function start() {
        if (timer === null) {
            timer = setInterval(function () {
                show((current + 1) % imgs.length);
            }, interval);
        }
    }

    function stop() {
        clearInterval(timer);
        timer = null;
    }

    // запуск и остановка по фокусу страницы
    window.addEventListener('focus', start);
    window.addEventListener('blur', stop);
    start();

    // каждый баннер ведет по своей ссылке
    imgs.forEach(function (img) {
        img.style.cursor = 'pointer';
        img.addEventListener('click', function () {
            location.href = img.dataset.link;
        });
    });
}