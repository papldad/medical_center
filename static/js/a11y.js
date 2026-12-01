// панель доступности: размер шрифта и цвета
const toggle = document.getElementById('a11y-toggle');
const box = document.getElementById('a11y-controls');
const content = document.querySelector('.content');

if (toggle) {
    toggle.addEventListener('change', function () {
        if (toggle.checked) {
            // элементы формы создаются при включении флажка
            box.innerHTML =
                '<div class="field"><label>Размер шрифта' +
                '<select id="a11y-size"><option>14</option><option selected>16</option><option>18</option><option>20</option></select>' +
                '</label></div>' +
                '<div class="field"><label>Цвет текста <input type="color" id="a11y-color" value="#222222"></label></div>' +
                '<div class="field"><label>Цвет фона <input type="color" id="a11y-bg" value="#dceafc"></label></div>';

            document.getElementById('a11y-size').addEventListener('change', function (e) {
                content.style.fontSize = e.target.value + 'px';
            });
            document.getElementById('a11y-color').addEventListener('input', function (e) {
                content.style.color = e.target.value;
            });
            document.getElementById('a11y-bg').addEventListener('input', function (e) {
                document.body.style.background = e.target.value;
            });
        } else {
            box.innerHTML = '';
            content.style.fontSize = '';
            content.style.color = '';
            document.body.style.background = '';
        }
    });
}