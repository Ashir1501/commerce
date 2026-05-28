// document.addEventListener('DOMContentLoaded', function(){
//     const closeButtons = document.querySelectorAll('.close-btn');
//     closeButtons.forEach(function(btn){
//         btn.addEventListener('click',function(event){
//             const msgBlock = btn.closest('.message');
//             if(msgBlock){
//                 const displayValue = window.getComputedStyle(msgBlock).display;
//                 console.log(displayValue)
//                 if(displayValue === 'flex'){
//                     msgBlock.style.display = 'none'
//                 }
//             }
//         });
//     });
// });


document.addEventListener('click', function(e) {
    if (e.target && e.target.classList.contains('close-btn')) {
        const msgBlock = e.target.closest('.message');
        if (msgBlock) {
            msgBlock.style.display = 'none';
        }
    }
});