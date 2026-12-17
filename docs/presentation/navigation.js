let current=0;const slides=[...document.querySelectorAll('.slide')];const counter=document.getElementById('counter');
function show(index){current=Math.max(0,Math.min(index,slides.length-1));slides.forEach((s,i)=>{s.classList.toggle('active',i===current);s.setAttribute('aria-hidden',String(i!==current));});counter.textContent=(current+1)+' / '+slides.length;location.hash=String(current+1);}
document.getElementById('prev').onclick=()=>show(current-1);document.getElementById('next').onclick=()=>show(current+1);
document.getElementById('notes').onclick=()=>document.body.classList.toggle('show-notes');
document.getElementById('print').onclick=()=>window.print();
document.addEventListener('keydown',e=>{if(['ArrowRight','PageDown',' '].includes(e.key)){e.preventDefault();show(current+1)}if(['ArrowLeft','PageUp'].includes(e.key)){e.preventDefault();show(current-1)}if(e.key==='Home')show(0);if(e.key==='End')show(slides.length-1)});
show((parseInt(location.hash.slice(1),10)||1)-1);
