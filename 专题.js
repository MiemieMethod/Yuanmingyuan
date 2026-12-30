(()=>{
const open=document.getElementById('topicOpen'),list=document.getElementById('topicList'),close=document.getElementById('topicClose');
open.addEventListener('click',()=>{list.showModal();list.scrollTop=0});
close.addEventListener('click',()=>list.close());
list.addEventListener('click',event=>{if(event.target===list){const b=list.getBoundingClientRect();if(event.clientX<b.left||event.clientX>b.right||event.clientY<b.top||event.clientY>b.bottom)list.close()}});
list.addEventListener('close',()=>open.focus({preventScroll:true}));
})();
