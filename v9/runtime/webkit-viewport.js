/* WebKit can keep a stale media-rule cascade after a viewport transition.
 * Invalidate the stylesheet cache once per changed viewport, without changing
 * presentation rules, game state, or native dialog focus.
 * Keep this compatibility path isolated so it can be retired after verification. */
(function(){
  'use strict';
  const ua=navigator.userAgent;
  if(!/AppleWebKit\//.test(ua)||/(?:Chrome|Chromium|CriOS|Edg|OPR)\//.test(ua))return;
  const sheetElement=document.createElement('style');
  sheetElement.id='gcc-webkit-viewport-invalidation';
  document.head.appendChild(sheetElement);
  let width=innerWidth,height=innerHeight;
  function refreshViewportCascade(){
    const nextWidth=innerWidth,nextHeight=innerHeight;
    if(width===nextWidth&&height===nextHeight)return;
    width=nextWidth;height=nextHeight;
    const sheet=sheetElement.sheet;
    if(!sheet)return;
    const index=sheet.insertRule(':root{--gcc-viewport-invalidation:1}',sheet.cssRules.length);
    sheet.deleteRule(index);
  }
  window.addEventListener('resize',refreshViewportCascade,{passive:true});
})();
