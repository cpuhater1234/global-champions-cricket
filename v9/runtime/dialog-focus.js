/* Retain the explicit draft dialog trigger rather than relying on a browser
 * to focus a button during pointer activation. Recover a replaced React node
 * by its semantic action and arguments; do not steal later user focus. */
 let draftDialogTrigger=null;
 function restoreDialogTrigger(opener){
  if(!opener)return;
  const action=opener.dataset?.action,args=opener.dataset?.args;
  const scene=ui.view;
  const resolve=()=>opener.isConnected?opener:action?[...stage.querySelectorAll('button[data-action]')].find(b=>b.dataset.action===action&&b.dataset.args===args):null;
  const restore=()=>{const target=resolve();if(target&&!target.disabled&&target.getClientRects().length)target.focus({preventScroll:true});};
  restore();
  if(action==='draftSquad')requestAnimationFrame(()=>{
   const active=document.activeElement;
   if(ui.view===scene&&!dialog.open&&!ui.modal&&(active===document.body||active===stage||active===dialog||dialog.contains(active)))restore();
  });
 }
