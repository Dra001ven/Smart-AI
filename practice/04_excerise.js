let quantity_display = document.querySelector('.show_quantity');
let add_1 = document.querySelector('.Add_crt');
let add_2 = document.querySelector('.Add_2');
let add_3 = document.querySelector('.Add_3');
let reset = document.querySelector('.Reset_quantity')
cart= 0
quantity_display.onclick = function(){
    console.log(`Cart quantity = ${cart}`);

};
add_1.onclick = function(){
    cart += 1;
    console.log(`Cart quantity = ${cart}`);
};
add_2.onclick = function() {
    cart += 2;
    console.log(`Cart quantity = ${cart}`);
};

add_3.onclick = function() {
    cart += 3;
    console.log(`Cart quantity = ${cart}`);

};

reset.onclick = function(){
    cart = 0;
    console.log(`Cart quantity = ${cart}`);
};
