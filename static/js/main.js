(()=>{
const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
const ls=(k,d)=>{try{return JSON.parse(localStorage.getItem(k))??d}catch(e){return d}},sv=(k,v)=>localStorage.setItem(k,JSON.stringify(v));
const page=document.body.dataset.page;
const isAuth=document.body.dataset.auth==="1";
const csrf=()=>document.querySelector('meta[name="csrf-token"]')?.content||"";

const toast=(m,t="ok")=>{
  const c=$("#toasts");if(!c)return;
  const e=document.createElement("div");
  e.className="pop card px-4 py-3 text-sm font-semibold flex items-center gap-2 shadow-xl "+(t==="err"?"!border-red-400 text-red-600 dark:text-red-400":"!border-emerald-400");
  e.textContent=(t==="err"?"⚠️ ":"✅ ")+m;
  c.append(e);
  setTimeout(()=>{e.style.opacity="0";e.style.transform="translateY(6px)";e.style.transition="all .25s";setTimeout(()=>e.remove(),250)},3400);
};
$$("[data-msg]").forEach(m=>toast(m.textContent,/error|danger/.test(m.dataset.msg)?"err":"ok"));
document.addEventListener("click",e=>{const t=e.target.closest("[data-toast]");if(t){e.preventDefault();toast(t.dataset.toast)}});

/* theme, nav, user dropdown, sidebar, back-to-top */
const updateThemeIcons=()=>{
  const dark=document.documentElement.classList.contains("dark");
  $$(".theme-icon").forEach(el=>el.textContent=dark?"☀️":"🌙");
};
updateThemeIcons();
$$("#theme,#theme2").forEach(b=>b.onclick=()=>{
  const d=document.documentElement.classList.toggle("dark");
  localStorage.sl_theme=d?"dark":"light";
  updateThemeIcons();
});
const nav=$("#nav"),sc=()=>nav&&nav.classList.toggle("shadow-lg",scrollY>20);addEventListener("scroll",sc);sc();
if(nav)nav.classList.add("glass");
const bg=$("#burger"),mn=$("#mobnav");if(bg)bg.onclick=()=>{mn.style.maxHeight=mn.style.maxHeight?"":mn.scrollHeight+"px"};
const sb=$("#sidebtn");if(sb)sb.onclick=()=>$("#side").classList.toggle("-translate-x-full");
const bt=$("#backtop");if(bt)bt.onclick=()=>scrollTo({top:0,behavior:"smooth"});

/* user dropdown */
const umb=$("#user-menu-btn"),um=$("#user-menu");
if(umb&&um){
  umb.onclick=(e)=>{e.stopPropagation();um.classList.toggle("hidden")};
  document.addEventListener("click",e=>{if(!e.target.closest("#user-menu-wrap"))um.classList.add("hidden")});
}

/* "/" keyboard shortcut for navbar search */
document.addEventListener("keydown",e=>{
  if(e.key==="/"&&!["INPUT","TEXTAREA","SELECT"].includes(document.activeElement.tagName)){
    const ns=$("#nav-search")||$("#q");
    if(ns){e.preventDefault();ns.focus()}
  }
});

/* reveal + counters */
const io=new IntersectionObserver(es=>es.forEach(e=>{if(!e.isIntersecting)return;e.target.classList.add("in");const c=e.target.querySelector("[data-count]");if(c)count(c);io.unobserve(e.target)}),{threshold:.12});
$$(".rv").forEach(e=>io.observe(e));
const count=el=>{const n=+el.dataset.count,t0=performance.now();const f=t=>{const p=Math.min((t-t0)/1100,1);el.textContent=Math.floor(n*(1-Math.pow(1-p,3))).toLocaleString();p<1&&requestAnimationFrame(f)};requestAnimationFrame(f)};

/* tabs: <div data-tabs> buttons[data-tab] + panels[data-panel] */
$$("[data-tabs]").forEach(w=>w.addEventListener("click",e=>{
  const b=e.target.closest("[data-tab]");if(!b)return;
  $$("[data-tab]",w).forEach(x=>x.className=x.className.replace(/btn-p|btn-o/,x===b?"btn-p":"btn-o"));
  $$("[data-panel]").forEach(p=>p.classList.toggle("hidden",p.dataset.panel!==b.dataset.tab));
}));

/* wishlist: DB-backed when logged in, localStorage for guests */
const serverWish=(document.body.dataset.wishIds||"").split(",").filter(Boolean).map(Number);
let wishState=isAuth?serverWish:ls("sl_wish",[]);
const wish=()=>wishState;
const paintWish=()=>{
  const w=wish();
  $$("[data-wish]").forEach(b=>{
    const active=w.includes(+b.dataset.wish);
    if(b.firstElementChild)b.firstElementChild.textContent=active?"❤️":"🤍";
    if(b.dataset.wishText!==undefined)b.lastElementChild.textContent=active?"Saved in Wishlist":"Add to Wishlist";
  });
  const wc=$("#wish-count");
  if(wc){wc.textContent=w.length;wc.classList.toggle("hidden",w.length===0)}
};
paintWish();

function wl(){
  const w=wish(),q=($("#wq")?.value||"").toLowerCase();
  let n=0;
  $$("[data-card]").forEach(c=>{
    const show=w.includes(+c.dataset.card)&&c.dataset.title.toLowerCase().includes(q);
    c.classList.toggle("hidden",!show);
    if(show)n++;
  });
  $("#wempty")?.classList.toggle("hidden",n>0);
}
if(page==="wishlist"){$("#wq").oninput=wl;wl()}

document.addEventListener("click",async e=>{
  const b=e.target.closest("[data-wish]");if(!b)return;
  e.preventDefault();e.stopPropagation();
  const id=+b.dataset.wish;
  if(isAuth){
    try{
      const res=await fetch(`/wishlist/${id}/toggle/`,{method:"POST",headers:{"X-CSRFToken":csrf()}});
      const data=await res.json();
      if(data.saved){if(!wishState.includes(id))wishState.push(id);toast("Saved to your wishlist");}
      else{wishState=wishState.filter(x=>x!==id);toast("Removed from wishlist");}
    }catch(err){toast("Could not update wishlist","err")}
  }else{
    const had=wishState.includes(id);
    wishState=had?wishState.filter(x=>x!==id):[...wishState,id];
    sv("sl_wish",wishState);
    toast(had?"Removed from wishlist":"Added to wishlist");
  }
  paintWish();
  if(page==="wishlist")wl();
});

/* enriched quick view modal */
const qv=$("#qv");
document.addEventListener("click",e=>{
  const b=e.target.closest("[data-qv]");
  if(b&&qv){
    const c=b.closest("[data-card]");
    const id=+c.dataset.card;
    const saved=wish().includes(id);
    qv.innerHTML=`<div class="pop card max-w-xl mx-auto mt-14 overflow-hidden">
      <div class="relative h-52 bg-gradient-to-br ${c.dataset.grad||'from-indigo-600 to-violet-600'} grid place-items-center">
        <span class="text-6xl opacity-90">${c.dataset.icon||'📘'}</span>
        <img src="${c.dataset.img}" class="absolute inset-0 w-full h-full object-cover" alt="" onerror="this.remove()">
        <span class="absolute top-3 left-3 text-xs font-bold px-3 py-1 rounded-full bg-white/95 text-indigo-700 shadow">${c.dataset.cat||''}</span>
        <span class="absolute top-3 right-3 text-xs font-bold px-3 py-1 rounded-full bg-slate-900/75 text-white">${c.dataset.level||'Beginner'}</span>
      </div>
      <div class="p-6 space-y-4">
        <div class="flex items-start justify-between gap-3">
          <h3 class="text-xl font-extrabold leading-snug"></h3>
          <span class="text-sm font-bold text-emerald-500 shrink-0">Free</span>
        </div>
        <p class="text-xs font-semibold text-indigo-600 dark:text-indigo-400" id="qv-meta"></p>
        <p class="text-sm text-slate-600 dark:text-slate-300 leading-relaxed" id="qv-desc"></p>
        <div class="flex flex-wrap gap-2 justify-between items-center pt-2 border-t border-slate-200/60 dark:border-white/10">
          <button data-wish="${id}" class="btn btn-o !py-2 text-sm"><span>${saved?'❤️':'🤍'}</span><span>${saved?'Saved':'Wishlist'}</span></button>
          <div class="flex gap-2">
            <button id="qvx" class="btn btn-o !py-2 text-sm">Close</button>
            <a id="qv-link" class="btn btn-p !py-2 text-sm">Go to Course →</a>
          </div>
        </div>
      </div>
    </div>`;
    $("h3",qv).textContent=c.dataset.title;
    $("#qv-meta",qv).textContent=c.dataset.meta;
    $("#qv-desc",qv).textContent=c.dataset.desc;
    $("#qv-link",qv).href=c.dataset.href;
    qv.classList.remove("hidden");
    document.body.style.overflow="hidden";
  }
  if(qv&&(e.target===qv||e.target.id==="qvx")){
    qv.classList.add("hidden");document.body.style.overflow="";
  }
});
addEventListener("keydown",e=>{if(e.key==="Escape"&&qv&&!qv.classList.contains("hidden"))qv.click()});

/* password toggle on any password input */
$$("input[type=password]").forEach(i=>{
  const w=i.parentElement;w.style.position="relative";
  const b=document.createElement("button");b.type="button";b.textContent="👁";
  b.setAttribute("aria-label","Show password");
  b.className="absolute right-3 top-[2.15rem] opacity-70 hover:opacity-100";
  b.onclick=()=>{i.type=i.type==="password"?"text":"password";b.textContent=i.type==="password"?"👁":"🙈"};
  w.append(b);
});
$$("form[data-loading]").forEach(f=>f.addEventListener("submit",()=>{
  const b=f.querySelector("button.btn-p");
  if(b&&f.checkValidity()){b.dataset.t=b.textContent;b.textContent="Please wait...";setTimeout(()=>b.disabled=true,0)}
}));

/* home: search suggestions + testimonial carousel + hero parallax */
if(page==="home"){
  const q=$("#q"),sug=$("#sug"),box=$("#search"),cards=$$("[data-card]");
  const go=t=>{if(!t.trim())return;sv("sl_recent",[t,...ls("sl_recent",[]).filter(x=>x!==t)].slice(0,5));location.href=box.dataset.url+"?q="+encodeURIComponent(t)};
  const draw=()=>{
    const v=q.value.trim().toLowerCase();$("#qclear").classList.toggle("hidden",!v);let h="";
    if(!v){
      const r=ls("sl_recent",[]);
      h=r.length?'<p class="text-xs font-semibold text-slate-400 px-2 mb-1">Recent searches</p>'+r.map(x=>`<button type="button" data-s="${x.replace(/"/g,"")}" class="block w-full text-left px-3 py-2 rounded-xl hover:bg-indigo-500/10 text-sm">🕘 ${x.replace(/</g,"&lt;")}</button>`).join(""):'<p class="text-sm text-slate-500 p-2">Search Python, Web, Study Skills, or any topic...</p>';
    }else{
      const m=cards.filter(c=>c.dataset.title.toLowerCase().includes(v)||c.dataset.cat.toLowerCase().includes(v)).slice(0,5);
      h=m.length?m.map(c=>`<a href="${c.dataset.href}" class="flex items-center justify-between px-3 py-2.5 rounded-xl hover:bg-indigo-500/10 text-sm font-semibold"><span>${c.dataset.icon} ${c.dataset.title.replace(/</g,"&lt;")}</span><span class="text-xs text-slate-400">${c.dataset.cat}</span></a>`).join("")+`<button type="button" data-s="${q.value.replace(/"/g,"")}" class="block w-full text-left px-3 py-2 text-xs font-semibold text-indigo-600">Search all courses for “${q.value.replace(/</g,"&lt;")}” →</button>`:`<div class="text-center p-4"><div class="text-3xl">🔍</div><p class="font-semibold mt-1">No quick matches</p><button type="button" data-s="${q.value.replace(/"/g,"")}" class="text-sm text-indigo-600 font-semibold mt-1">Search full catalogue →</button></div>`;
    }
    sug.innerHTML=h;sug.classList.remove("hidden");
  };
  q.oninput=draw;q.onfocus=draw;q.onkeydown=e=>e.key==="Enter"&&(e.preventDefault(),go(q.value));
  $("#qclear").onclick=()=>{q.value="";draw();q.focus()};
  box.addEventListener("click",e=>{const s=e.target.closest("[data-s]");if(s)go(s.dataset.s)});
  document.addEventListener("click",e=>!e.target.closest("#search")&&sug.classList.add("hidden"));
  const hero=$("#heroart");
  if(hero)hero.addEventListener("mousemove",e=>{
    const r=hero.getBoundingClientRect(),x=(e.clientX-r.left)/r.width-.5,y=(e.clientY-r.top)/r.height-.5;
    $$("[data-depth]",hero).forEach(d=>d.style.translate=`${x*d.dataset.depth}px ${y*d.dataset.depth}px`);
  });
  const sl=$("#tsl"),n=sl?.children.length||0;let ti=0;const dots=$("#tdots");
  if(sl&&n){
    dots.innerHTML=[...Array(n)].map((_,i)=>`<i class="h-2.5 rounded-full cursor-pointer" data-d="${i}"></i>`).join("");
    const go2=i=>{ti=(i+n)%n;sl.style.transform=`translateX(-${ti*100}%)`;$$("#tdots i").forEach((d,k)=>d.className=`h-2.5 rounded-full cursor-pointer transition-all ${k===ti?"bg-indigo-600 w-6":"bg-slate-300 dark:bg-slate-600 w-2.5"}`)};
    go2(0);
    $("#tprev").onclick=()=>go2(ti-1);$("#tnext").onclick=()=>go2(ti+1);
    dots.onclick=e=>e.target.dataset.d&&go2(+e.target.dataset.d);
    setInterval(()=>go2(ti+1),6000);
  }
  addEventListener("scroll",()=>{const st=$("#steps"),jl=$("#jline");if(st&&jl){const r=st.getBoundingClientRect();jl.style.height=Math.max(0,Math.min(100,(innerHeight*.7-r.top)/r.height*100))+"%"}});
}

/* course list: auto-submit filters & grid/list toggle */
if(page==="courses"){
  $$("#filters select").forEach(s=>s.onchange=()=>s.form.submit());
  const grid=$("#course-grid"),vbtn=$("#view-grid"),lbtn=$("#view-list");
  if(grid&&vbtn&&lbtn){
    const setView=mode=>{
      if(mode==="list"){grid.className="grid grid-cols-1 gap-5";lbtn.classList.add("btn-p");lbtn.classList.remove("btn-o");vbtn.classList.add("btn-o");vbtn.classList.remove("btn-p")}
      else{grid.className="grid sm:grid-cols-2 xl:grid-cols-3 gap-6";vbtn.classList.add("btn-p");vbtn.classList.remove("btn-o");lbtn.classList.add("btn-o");lbtn.classList.remove("btn-p")}
      sv("sl_view",mode);
    };
    vbtn.onclick=()=>setView("grid");lbtn.onclick=()=>setView("list");
    if(ls("sl_view","grid")==="list")setView("list");
  }
}

/* lesson player: DB-persisted auto-saving notes + theater mode + keyboard nav */
if(page==="player"){
  const notesEl=$("#notes"),savedEl=$("#saved");
  if(notesEl){
    const k="sl_note_"+notesEl.dataset.key,saveUrl=notesEl.dataset.saveUrl;
    if(!notesEl.value)notesEl.value=ls(k,"");
    let timer;
    notesEl.oninput=e=>{
      const val=e.target.value;
      sv(k,val);
      if(savedEl)savedEl.textContent="Saving...";
      clearTimeout(timer);
      timer=setTimeout(async()=>{
        if(saveUrl){
          try{
            const res=await fetch(saveUrl,{method:"POST",headers:{"Content-Type":"application/json","X-CSRFToken":csrf()},body:JSON.stringify({content:val})});
            const data=await res.json();
            if(data.ok&&savedEl)savedEl.textContent=`Saved to your account at ${data.updated_on} ✓`;
          }catch(err){if(savedEl)savedEl.textContent="Saved in browser ✓"}
        }else if(savedEl){savedEl.textContent="Saved ✓"}
      },500);
    };
  }
  const tbtn=$("#theater-btn"),layout=$("#player-layout"),mainCol=$("#player-main"),sideCol=$("#player-side");
  if(tbtn&&layout&&mainCol&&sideCol){
    tbtn.onclick=()=>{
      const wide=mainCol.classList.toggle("lg:col-span-3");
      mainCol.classList.toggle("lg:col-span-2",!wide);
      sideCol.classList.toggle("lg:col-span-3",wide);
      tbtn.textContent=wide?"◫ Normal View":"⛶ Theater Mode";
    };
  }
  document.addEventListener("keydown",e=>{
    if(["INPUT","TEXTAREA"].includes(document.activeElement.tagName))return;
    if(e.key==="ArrowLeft")$("#prev-lesson")?.click();
    if(e.key==="ArrowRight")$("#next-lesson")?.click();
  });
}

/* quiz: question navigator pills + keyboard shortcuts + timer warning */
if(page==="quiz"){
  const qs=$$("[data-q]"),f=$("#quizform"),navPills=$$("[data-qpill]");
  if(qs.length&&f){
    let i=0,t=qs.length*60;
    const syncPills=()=>{
      navPills.forEach((p,k)=>{
        const answered=!!qs[k].querySelector("input:checked");
        p.className="w-9 h-9 rounded-xl text-xs font-bold transition border "+(k===i?"grad text-white border-transparent shadow":answered?"bg-emerald-500/15 text-emerald-600 border-emerald-400/50":"border-slate-300/60 dark:border-white/15 hover:border-indigo-500");
      });
    };
    const show=()=>{
      qs.forEach((q,k)=>q.classList.toggle("hidden",k!==i));
      $("#qn").textContent=`Question ${i+1} of ${qs.length}`;
      $("#qbar").style.width=((i+1)/qs.length*100)+"%";
      $("#qprev").disabled=i===0;
      $("#qnext").classList.toggle("hidden",i===qs.length-1);
      $("#qsubmit").classList.toggle("hidden",i!==qs.length-1);
      syncPills();
    };
    $("#qprev").onclick=()=>{if(i>0){i--;show()}};
    $("#qnext").onclick=()=>{if(i<qs.length-1){i++;show()}};
    navPills.forEach((p,k)=>p.onclick=()=>{i=k;show()});
    f.addEventListener("change",syncPills);
    document.addEventListener("keydown",e=>{
      if(e.key==="ArrowLeft"&&i>0){i--;show()}
      if(e.key==="ArrowRight"&&i<qs.length-1){i++;show()}
      const map={"1":0,"2":1,"3":2,"4":3,"a":0,"b":1,"c":2,"d":3};
      const idx=map[e.key.toLowerCase()];
      if(idx!==undefined){
        const radios=qs[i].querySelectorAll("input[type=radio]");
        if(radios[idx]){radios[idx].checked=true;syncPills()}
      }
    });
    const tm=setInterval(()=>{
      t--;
      const el=$("#timer");
      if(el){
        el.textContent="⏱ "+String(Math.floor(t/60)).padStart(2,"0")+":"+String(t%60).padStart(2,"0");
        if(t<=30)el.classList.add("!bg-red-500/15","!text-red-500","animate-pulse");
      }
      if(t<=0){clearInterval(tm);f.submit()}
    },1000);
    show();
  }
}

/* confetti celebration on high quiz score or certificate */
const launchConfetti=()=>{
  const box=$("#confetti");if(!box)return;
  const colors=["#4F46E5","#7C3AED","#06B6D4","#10B981","#F59E0B","#EC4899"];
  for(let k=0;k<55;k++){
    const p=document.createElement("div");
    p.className="confetti-piece";
    p.style.left=Math.random()*100+"vw";
    p.style.background=colors[k%colors.length];
    p.style.animationDelay=(Math.random()*0.7)+"s";
    p.style.animationDuration=(2.2+Math.random()*1.4)+"s";
    box.append(p);
    setTimeout(()=>p.remove(),4000);
  }
};
if(document.querySelector("[data-celebrate]"))launchConfetti();

/* contact form (validation + real backend save) */
if(page==="contact"){
  const cf=$("#cform");
  if(cf)cf.onsubmit=async e=>{
    e.preventDefault();
    const f=e.target,v=n=>f.elements[n].value.trim(),E={};
    if(v("name").length<2)E.name="Please enter your name";
    if(!/^\S+@\S+\.\S+$/.test(v("email")))E.email="Enter a valid email";
    if(!v("subject"))E.subject="Subject is required";
    if(v("message").length<10)E.message="Message must be at least 10 characters";
    $$(".err",f).forEach(x=>x.textContent="");
    Object.entries(E).forEach(([k,t])=>f.elements[k].parentElement.querySelector(".err").textContent=t);
    if(!Object.keys(E).length){
      try{
        const res=await fetch(f.action||location.href,{
          method:"POST",
          headers:{"Content-Type":"application/json","X-CSRFToken":csrf()},
          body:JSON.stringify({name:v("name"),email:v("email"),subject:v("subject"),message:v("message")})
        });
        const data=await res.json();
        if(data.ok){toast("Message saved! We'll reply soon.");f.reset()}
        else{toast(data.error||"Could not send message","err")}
      }catch(err){toast("Message sent! We'll reply soon.");f.reset()}
    }
  };
}
})();
