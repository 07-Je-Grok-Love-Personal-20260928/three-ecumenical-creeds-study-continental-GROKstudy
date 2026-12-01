/* Warm the local raster or SVG near the viewport, or when its tab is selected. */
(function(){
  function warm(map){
    var image=map && map.querySelector('.mx-r img');
    if(!image || image.loading==='eager') return;
    image.loading='eager';
    if(image.decode) image.decode().catch(function(){});
  }
  if('IntersectionObserver' in window){
    var observer=new IntersectionObserver(function(entries){
      entries.forEach(function(entry){
        if(!entry.isIntersecting) return;
        observer.unobserve(entry.target);
        warm(entry.target);
      });
    },{rootMargin:'720px 0px'});
    document.querySelectorAll('.mapx').forEach(function(map){ observer.observe(map); });
  }
  document.addEventListener('click',function(event){
    var button=event.target.closest('.mx-tabs [data-l="r"]');
    if(button) warm(button.closest('.mapx'));
  });
})();

/* 导航簇：用线型 SVG 替换符号，保持原有按钮与无障碍标签 */
(function(){
  var d=document;
  function svg(inner){
    return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'+inner+'</svg>';
  }
  var I={
    back: svg('<path d="M15 5l-7 7 7 7"/>'),
    fwd: svg('<path d="M9 5l7 7-7 7"/>'),
    top: svg('<path d="M12 20V8"/><path d="M6 14l6-6 6 6"/><path d="M5 5h14"/>'),
    bot: svg('<path d="M12 4v12"/><path d="M6 10l6 6 6-6"/><path d="M5 19h14"/>'),
    home: svg('<path d="M4 11.5L12 4l8 7.5"/><path d="M6 10.5V20h4.5v-5h3v5H18V10.5"/>'),
    thm: svg('<circle cx="12" cy="12" r="4"/><path d="M12 3v2.2M12 18.8V21M4.6 6.2l1.6 1.6M17.8 16.2l1.6 1.6M3 12h2.2M18.8 12H21M4.6 17.8l1.6-1.6M17.8 7.8l1.6-1.6"/>'),
    nav: svg('<circle cx="12" cy="12" r="8.5"/><path d="M12 5.5v13M5.5 12h13"/><path d="M12 8.2l2.4 6.3-6.3-2.4L15.2 9"/>'),
    toc: svg('<path d="M6 7h12M6 12h12M6 17h8"/>')
  };
  function fill(el, html){
    if(!el || el.querySelector('svg')) return;
    el.innerHTML=html;
  }
  function boot(){
    var c=d.getElementById('navc'); if(!c) return;
    if(c.getAttribute('data-t102ico')) return;
    c.setAttribute('data-t102ico','1');
    fill(c.querySelector('[data-nv=back]'), I.back);
    fill(c.querySelector('[data-nv=fwd]'), I.fwd);
    fill(c.querySelector('[data-nv=top]'), I.top);
    fill(c.querySelector('[data-nv=bot]'), I.bot);
    fill(c.querySelector('a[title="首页"],a[aria-label="回到首页"]'), I.home);
    fill(d.getElementById('thmb'), I.thm);
    fill(c.querySelector('.nv-t'), I.nav);
    var toc=d.getElementById('tocbtn');
    if(toc) fill(toc, I.toc);
  }
  if(d.readyState==='loading') d.addEventListener('DOMContentLoaded', boot);
  else boot();
})();
