// расчет стоимости с промокодом
const calcForm = document.getElementById('calc-form');
if (calcForm) {
    calcForm.addEventListener('submit', function (e) {
        e.preventDefault();
        const price = parseFloat(calcForm.service.value) || 0;
        const code = calcForm.promo.value.trim().toUpperCase();
        const discount = promoData[code] || 0;
        const total = price - price * discount / 100;
        document.getElementById('calc-result').textContent =
            'Цена: ' + price + ' BYN, скидка ' + discount + '%, итог: ' + total.toFixed(2) + ' BYN';
    });
}