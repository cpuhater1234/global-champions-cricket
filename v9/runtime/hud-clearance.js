 const hud=document.getElementById('g8hud');
 if(hud){
  // Observe layout, but never write into the same ResizeObserver delivery cycle.
  // Only publish a changed height; unrelated width changes require no write.
  let headerFrame=0;
  const measureHeader=()=>{
   headerFrame=0;
   const height=Math.ceil(hud.getBoundingClientRect().height)+'px';
   const rootStyle=document.documentElement.style;
   if(rootStyle.getPropertyValue('--gcc-hud-height')!==height)rootStyle.setProperty('--gcc-hud-height',height);
  };
  const scheduleHeader=()=>{if(!headerFrame)headerFrame=requestAnimationFrame(measureHeader);};
  measureHeader();
  if(typeof ResizeObserver!=='undefined')new ResizeObserver(scheduleHeader).observe(hud);
  window.addEventListener('resize',scheduleHeader,{passive:true});
 }
