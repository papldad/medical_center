// === дата рождения ===
document.getElementById('birth-form').addEventListener('submit', function (e) {
    e.preventDefault();
    const date = new Date(document.getElementById('birth-date').value);
    const now = new Date();
    let age = now.getFullYear() - date.getFullYear();
    if (now.getMonth() < date.getMonth() ||
        (now.getMonth() === date.getMonth() && now.getDate() < date.getDate())) {
        age--;
    }
    const days = ['воскресенье', 'понедельник', 'вторник', 'среда', 'четверг', 'пятница', 'суббота'];
    if (age >= 18) {
        document.getElementById('birth-result').textContent =
            'Вам ' + age + ' лет. Вы родились в ' + days[date.getDay()] + '.';
    } else {
        alert('Несовершеннолетним нужно разрешение родителей на использование сайта!');
        document.getElementById('birth-result').textContent = 'Вам ' + age + ' лет.';
    }
});

// === матрица ===
let matrix = [];
const matrixBox = document.getElementById('matrix-box');

function drawMatrix() {
    let html = '<table>';
    for (let i = 0; i < matrix.length; i++) {
        html += '<tr>';
        for (let j = 0; j < matrix[i].length; j++) {
            html += '<td class="matrix-cell">' + matrix[i][j] + '</td>';
        }
        html += '</tr>';
    }
    matrixBox.innerHTML = html + '</table>';
}

document.getElementById('matrix-form').addEventListener('submit', function (e) {
    e.preventDefault();
    const n = parseInt(document.getElementById('matrix-size').value);
    matrix = [];
    for (let i = 0; i < n; i++) {
        const row = [];
        for (let j = 0; j < n; j++) {
            row.push(Math.floor(Math.random() * 20) + 1);
        }
        matrix.push(row);
    }
    drawMatrix();
});

document.getElementById('matrix-transpose').addEventListener('click', function () {
    if (matrix.length === 0) return;
    const res = [];
    for (let i = 0; i < matrix.length; i++) {
        const row = [];
        for (let j = 0; j < matrix.length; j++) {
            row.push(matrix[j][i]);
        }
        res.push(row);
    }
    matrix = res;
    drawMatrix();
});

// подсветка ячеек кликом
matrixBox.addEventListener('click', function (e) {
    const cell = e.target;
    if (!cell.classList.contains('matrix-cell')) return;
    const value = parseInt(cell.textContent);
    cell.className = 'matrix-cell ' + (value % 2 === 0 ? 'sel-even' : 'sel-odd');
});

// === классы и декоратор ===
const out = document.getElementById('class-out');

// декоратор: печатает факт вызова метода
function logCall(obj, methodName) {
    const old = obj[methodName];
    obj[methodName] = function () {
        out.textContent += 'вызов метода ' + methodName + '\n';
        return old.apply(this, arguments);
    };
}

// вариант 1: прототипное наследование
function ServiceProto(name, price) {
    this._name = name;
    this._price = price;
}
ServiceProto.prototype.getName = function () { return this._name; };
ServiceProto.prototype.setName = function (v) { this._name = v; };
ServiceProto.prototype.getPrice = function () { return this._price; };
ServiceProto.prototype.setPrice = function (v) { this._price = v; };
ServiceProto.prototype.info = function () { return this._name + ': ' + this._price + ' BYN'; };

function PaidServiceProto(name, price, discount) {
    ServiceProto.call(this, name, price);
    this._discount = discount;
}
PaidServiceProto.prototype = Object.create(ServiceProto.prototype);
PaidServiceProto.prototype.getDiscount = function () { return this._discount; };
PaidServiceProto.prototype.info = function () {
    return ServiceProto.prototype.info.call(this) + ', скидка ' + this._discount + '%';
};

// вариант 2: class / extends
class ServiceClass {
    constructor(name, price) {
        this._name = name;
        this._price = price;
    }
    get name() { return this._name; }
    set name(v) { this._name = v; }
    get price() { return this._price; }
    set price(v) { this._price = v; }
    info() { return this._name + ': ' + this._price + ' BYN'; }
}

class PaidServiceClass extends ServiceClass {
    constructor(name, price, discount) {
        super(name, price);
        this._discount = discount;
    }
    get discount() { return this._discount; }
    info() { return super.info() + ', скидка ' + this._discount + '%'; }
}

document.getElementById('class-demo').addEventListener('click', function () {
    out.textContent = '';
    const p = new PaidServiceProto('Консультация терапевта', 50, 10);
    logCall(p, 'info');
    out.textContent += 'прототип: ' + p.info() + '\n';
    p.setPrice(60);
    out.textContent += 'после setPrice: ' + p.getPrice() + ' BYN\n\n';

    const c = new PaidServiceClass('УЗИ', 80, 15);
    logCall(c, 'info');
    out.textContent += 'class: ' + c.info() + '\n';
    c.name = 'УЗИ брюшной полости';
    out.textContent += 'после set name: ' + c.name + '\n';
});

// === кубики (вариант 11) ===
const cubes = [];

document.getElementById('cube-form').addEventListener('submit', function (e) {
    e.preventDefault();
    const edge = parseInt(document.getElementById('cube-edge').value);
    const color = document.getElementById('cube-color').value;
    cubes.push({ edge: edge, color: color });
    const li = document.createElement('li');
    li.textContent = 'кубик: ребро ' + edge + ' см, цвет ' + color;
    document.getElementById('cube-list').appendChild(li);
});

document.getElementById('cube-solve').addEventListener('click', function () {
    const colors = ['красный', 'желтый', 'синий', 'зеленый'];
    const result = {};
    colors.forEach(function (c) { result[c] = { count: 0, volume: 0 }; });
    cubes.forEach(function (cube) {
        result[cube.color].count += 1;
        result[cube.color].volume += cube.edge ** 3;
    });
    let text = '';
    let total = 0;
    colors.forEach(function (c) {
        text += c + ': штук ' + result[c].count + ', объем ' + result[c].volume + ' см3\n';
        total += result[c].volume;
    });
    text += 'общий объем: ' + total + ' см3';
    document.getElementById('cube-out').textContent = text;
});