/* t120: hide the bottom-right dock on scroll-down; reshow on scroll-up or after 1.2s idle. */
(function(){
  var d=document, w=window;
  var dock=d.getElementById('nvdock');
  if(!dock) return;
  var launch=d.getElementById('nvlaunch');
  var lastY=w.scrollY||0;
  var idle=0;
  var ticking=false;

  function busy(){
    if(launch && launch.hasAttribute('open')) return true;
    if(d.body && d.body.classList.contains('tocopen')) return true;
    try{
      if(dock.matches(':hover, :focus-within')) return true;
    }catch(e){}
    var ae=d.activeElement;
    if(ae && dock.contains(ae)) return true;
    return false;
  }
  function show(){
    dock.classList.remove('is-away');
    dock.classList.remove('dim');
  }
  function hide(){
    if(busy()){ show(); return; }
    dock.classList.add('is-away');
  }

  w.addEventListener('scroll', function(){
    if(ticking) return;
    ticking=true;
    w.requestAnimationFrame(function(){
      ticking=false;
      var y=w.scrollY||0;
      var dy=y-lastY;
      lastY=y;
      if(busy() || y<8){ show(); }
      else if(dy>6) hide();
      else if(dy<-4) show();
      w.clearTimeout(idle);
      idle=w.setTimeout(show, 1200);
    });
  }, {passive:true});

  dock.addEventListener('focusin', show);
  dock.addEventListener('mouseenter', show);
  if(launch){
    launch.addEventListener('toggle', function(){
      if(launch.hasAttribute('open')) show();
    });
  }
})();


/* t120: memory-map tab switcher */
(function(){
  document.querySelectorAll('.mmap').forEach(function(root){
    var on=root.querySelector('.mmap-tab.on, .mmap-tab[aria-selected="true"]');
    var key=on && on.getAttribute('data-pane');
    root.querySelectorAll('.mmap-pane').forEach(function(p){
      var show=!key || p.getAttribute('data-pane')===key;
      if(show) p.removeAttribute('hidden'); else p.setAttribute('hidden','');
      p.classList.toggle('hidden', !show);
    });
  });
  document.addEventListener('click', function(e){
    var b=e.target.closest('.mmap-tab');
    if(!b) return;
    var root=b.closest('.mmap'); if(!root) return;
    var pane=b.getAttribute('data-pane');
    root.querySelectorAll('.mmap-tab').forEach(function(x){
      var on=x===b;
      x.classList.toggle('on', on);
      x.setAttribute('aria-selected', on?'true':'false');
    });
    root.querySelectorAll('.mmap-pane').forEach(function(p){
      var show=p.getAttribute('data-pane')===pane;
      if(show) p.removeAttribute('hidden'); else p.setAttribute('hidden','');
      p.classList.toggle('hidden', !show);
    });
  });
})();

/* t120: TOC — 1/2/3/全部, filter, move current part to top, site-page list */
(function(){
  var d=document, toc=d.getElementById('toc');
  if(!toc) return;
  function $(s,r){return (r||d).querySelector(s)}
  function $$(s,r){return [].slice.call((r||d).querySelectorAll(s))}
  function hydrateT1(li){
    if(!li) return;
    var tm=li.querySelector(':scope > template.t1pack');
    if(!tm) return;
    li.appendChild(tm.content.cloneNode(true));
    tm.remove();
  }
  function setOpen(li, open){
    if(!li) return;
    if(open && li.classList.contains('t1')) hydrateT1(li);
    li.classList.toggle('closed', !open);
    var g=li.classList.contains('t1')?$('.tg',li):$('.tg2',li)||$('.tg3',li);
    if(g) g.setAttribute('aria-expanded', open?'true':'false');
  }
  var level='page';
  function applyLevel(lv, persist){
    level=lv;
    var current=toc.querySelector('.t1.cur');
    $$('#toc .t1').forEach(function(li){
      li.classList.toggle('is-focus',li===current);
      if(lv==='1'||lv==='page'&&li!==current){ setOpen(li, false); return; }
      setOpen(li, true);
      $$('.t2.has',li).forEach(function(t2){ setOpen(t2,lv==='3'||lv==='all'); });
      $$('.t3.has',li).forEach(function(t3){ setOpen(t3,lv==='all'); });
    });
    $$('.toclv [data-toclv]', toc).forEach(function(b){
      var on=b.getAttribute('data-toclv')===lv;
      b.setAttribute('aria-pressed', on?'true':'false');
      b.classList.toggle('on', on);
    });
    if(persist!==false){ try{localStorage.setItem('ui.toclv', lv)}catch(e){} }
  }
  function bootChrome(){
    var head=$('.tochead', toc); if(!head) return;
    var box=$('.toclv', toc) || $('#toc .tocbtns');
    if(!box){ box=d.createElement('span'); box.className='tocbtns toclv'; head.appendChild(box); }
    box.classList.add('toclv');
    box.setAttribute('role','group');
    box.setAttribute('aria-label','目录展开到哪一级');
    box.innerHTML=
      '<button type="button" class="btn ghost tocctl" data-toclv="page" title="只展开当前页面">本页</button>'+
      '<button type="button" class="btn ghost tocctl" data-toclv="1" title="只显示一级标题">1级</button>'+
      '<button type="button" class="btn ghost tocctl" data-toclv="2" title="展开到二级标题">2级</button>'+
      '<button type="button" class="btn ghost tocctl" data-toclv="3" title="展开到三级标题">3级</button>'+
      '<button type="button" class="btn ghost tocctl" data-toclv="all" title="展开全部层级">全部</button>';
    if(!$('#tocq', toc)){
      var q=d.createElement('input');
      q.type='search'; q.id='tocq'; q.placeholder='筛选目录…'; q.setAttribute('aria-label','筛选目录');
      var after=box.nextSibling;
      if(after) head.parentNode.insertBefore(q, head.nextSibling);
      else toc.insertBefore(q, head.nextSibling);
    }
    if(!$('#toc .tocpages')){
      var pages=d.createElement('div');
      pages.className='tocpages';
      var links=$$('#ptabs a');
      if(links.length){
        pages.innerHTML='<b>全站页面 · '+links.length+' 页</b>'+
          links.map(function(a){
            var href=a.getAttribute('href')||'';
            var on=a.classList.contains('on')||a.getAttribute('aria-current')==='page'?' on':'';
            return '<a href="'+href+'" class="'+on.trim()+'">'+(a.textContent||href)+'</a>';
          }).join('');
        toc.appendChild(pages);
      }
    }
    var q=$('#tocq', toc);
    if(q && !q._t120){
      q._t120=1;
      q.addEventListener('input', function(){
        var v=(q.value||'').trim().toLowerCase();
        $$('#toc .t1, #toc .t2, #toc .t3').forEach(function(li){ li.classList.remove('hidden'); });
        if(!v){ applyLevel(level,false); return; }
        $$('#toc .t1').forEach(hydrateT1);
        $$('#toc .t1, #toc .t2, #toc .t3').forEach(function(li){
          var sub=[].some.call(li.querySelectorAll('a'), function(x){ return (x.textContent||'').toLowerCase().indexOf(v)>=0; });
          li.classList.toggle('hidden', !sub);
          if(sub) setOpen(li, true);
        });
      });
    }
    box.addEventListener('click', function(e){
      var b=e.target.closest('[data-toclv]');
      if(!b) return;
      if(q&&q.value){ q.value=''; q.dispatchEvent(new Event('input')); }
      applyLevel(b.getAttribute('data-toclv'), true);
    });
  }
  bootChrome();
  try{
    var s=localStorage.getItem('ui.toclv');
    if(['page','1','2','3','all'].indexOf(s)!==-1) level=s;
  }catch(e){}
  applyLevel(level,false);
})();

/* t120: lazy-init heavy viz when it approaches the viewport */
(function(){
  if(!('IntersectionObserver' in window)) return;
  var io=new IntersectionObserver(function(es){
    es.forEach(function(e){
      if(!e.isIntersecting) return;
      io.unobserve(e.target);
      e.target.classList.add('is-warm');
      var mer=e.target.querySelector('.mermaid, [data-mermaid]');
      if(mer && window.mermaid && mer.getAttribute('data-processed')!=='true'){
        try{ window.mermaid.init(undefined, mer); }catch(err){}
      }
    });
  }, {rootMargin:'600px 0px', once:true});
  document.querySelectorAll('.mapx, .mmap, figure.svg, .t90viz, .mermaid').forEach(function(x){ io.observe(x); });
})();
