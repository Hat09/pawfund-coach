'use strict';
/* PawFund Coach — in-browser inference. Coefficients exported from the Kaggle
   notebook (notebook/pawfund_coach.ipynb); identical encoding to Python. */
const MODEL = {"features": ["log_goal", "duration", "photos", "story", "updates", "log_followers", "past_rate", "past_n", "urgency", "has_video", "channels", "matching", "weekend", "need_vet", "need_rescue", "need_shelter", "species_cat", "species_other"], "mu": [0.185269, 1.017375, 0.523472, 0.719428, 0.388819, 0.737589, 0.462755, 0.201854, 0.350556, 0.273958, 0.497448, 0.16375, 0.305625, 0.291458, 0.195417, 0.162917, 0.395625, 0.0775], "sd": [0.899355, 0.447485, 0.273891, 0.4801, 0.320174, 0.1507, 0.208227, 0.101718, 0.323937, 0.445988, 0.355472, 0.370049, 0.460672, 0.454434, 0.396521, 0.36929, 0.488985, 0.267383], "logistic_w": [-0.99415, 0.07388, 0.252881, 0.186616, 0.226862, 0.16089, 0.244262, 0.031462, 0.124509, 0.142432, 0.15714, 0.307032, -0.022005, 0.128301, 0.122464, -0.072793, -0.102138, -0.057276], "logistic_b": 0.536938, "ridge_w": [-0.171121, 0.015814, 0.035827, 0.029611, 0.035105, 0.028523, 0.026265, 0.002057, 0.026215, 0.03016, 0.031785, 0.051003, 0.006678, 0.024211, 0.015962, -0.015035, -0.005734, -0.005389], "ridge_mean": 0.733622, "metrics_test": {"AUC": 0.7525, "logloss": 0.5682, "Brier": 0.194, "accuracy": 0.7}, "trained_on": "synthetic campaigns, seed 42, n=6000 (see notebook)"};

function encode(c){
  return [
    Math.log(c.goal_usd/500),
    c.duration_days/30,
    Math.min(c.photos,6)/6,
    Math.min(c.story_words,600)/300,
    Math.min(c.updates_per_week,3)/3,
    Math.log1p(c.followers)/9.21,
    c.past_success_rate,
    Math.min(c.past_campaigns,20)/20,
    c.urgency/3,
    c.has_video?1:0,
    c.share_channels/4,
    c.matching_sponsor?1:0,
    c.weekend_launch?1:0,
    c.need_type==='vet'?1:0,
    c.need_type==='rescue'?1:0,
    c.need_type==='shelter'?1:0,
    c.species==='cat'?1:0,
    c.species==='other'?1:0,
  ];
}
function predict(c){
  const x=encode(c);
  let logit=MODEL.logistic_b, ratio=MODEL.ridge_mean;
  for(let i=0;i<x.length;i++){
    const z=(x[i]-MODEL.mu[i])/MODEL.sd[i];
    logit+=z*MODEL.logistic_w[i];
    ratio+=z*MODEL.ridge_w[i];
  }
  const p=1/(1+Math.exp(-logit));
  ratio=Math.max(0,Math.min(1.6,ratio));
  return {p, ratio, expected: ratio*c.goal_usd};
}
const FIXES=[
  {id:'matching', label:'Find a matching sponsor (doubles gifts)', apply:c=>({...c,matching_sponsor:1}), when:c=>!c.matching_sponsor},
  {id:'photos', label:'Add photos (up to 6)', apply:c=>({...c,photos:6}), when:c=>c.photos<6},
  {id:'updates', label:'Post updates 3x per week', apply:c=>({...c,updates_per_week:3}), when:c=>c.updates_per_week<3},
  {id:'story', label:'Write a fuller story (~450 words)', apply:c=>({...c,story_words:450}), when:c=>c.story_words<450},
  {id:'channels', label:'Share on 4 channels', apply:c=>({...c,share_channels:4}), when:c=>c.share_channels<4},
  {id:'video', label:'Add a short video', apply:c=>({...c,has_video:1}), when:c=>!c.has_video},
  {id:'goal', label:'Split the goal in half (phase 1)', apply:c=>({...c,goal_usd:Math.max(50,Math.round(c.goal_usd/2))}), when:c=>c.goal_usd>200},
  {id:'duration', label:'Extend to 45 days', apply:c=>({...c,duration_days:45}), when:c=>c.duration_days<45},
];
function rankedFixes(c){
  const base=predict(c).p;
  return FIXES.filter(f=>f.when(c))
    .map(f=>({id:f.id,label:f.label,gain:predict(f.apply(c)).p-base,apply:f.apply}))
    .filter(f=>f.gain>0.002)
    .sort((a,b)=>b.gain-a.gain);
}
if(typeof module!=='undefined') module.exports={MODEL,encode,predict,rankedFixes};

/* ---- browser UI ---- */
if(typeof document!=='undefined'){
  const form=document.getElementById('campaign-form');
  const $=id=>document.getElementById(id);
  function readForm(){
    const d=new FormData(form); const num=(k,def)=>{const v=parseFloat(d.get(k));return Number.isFinite(v)?v:def;};
    return {
      title:(d.get('title')||'Untitled campaign').toString().slice(0,80),
      species:d.get('species'), need_type:d.get('need_type'),
      goal_usd:Math.max(10,num('goal_usd',500)), duration_days:num('duration_days',30),
      photos:num('photos',0), story_words:num('story_words',0),
      updates_per_week:num('updates_per_week',0), followers:Math.max(0,num('followers',0)),
      past_campaigns:num('past_campaigns',0),
      past_success_rate:Math.max(0,Math.min(1,num('past_success_rate',0))),
      urgency:parseInt(d.get('urgency'),10)||0, share_channels:num('share_channels',0),
      has_video:form.has_video.checked?1:0,
      matching_sponsor:form.matching_sponsor.checked?1:0,
      weekend_launch:form.weekend_launch.checked?1:0,
    };
  }
  function writeForm(c){
    for(const k of ['goal_usd','duration_days','photos','story_words','updates_per_week','followers','past_campaigns','past_success_rate','share_channels'])
      if(form[k]) form[k].value=c[k];
    form.has_video.checked=!!c.has_video;
    form.matching_sponsor.checked=!!c.matching_sponsor;
    form.weekend_launch.checked=!!c.weekend_launch;
  }
  function render(){
    const c=readForm(); const r=predict(c);
    $('p-reach').textContent=Math.round(r.p*100)+'%';
    $('exp-raised').textContent='$'+Math.round(r.expected).toLocaleString();
    $('meter-fill').style.width=(r.p*100)+'%';
    const ul=$('fixes'); ul.innerHTML='';
    const fixes=rankedFixes(c);
    if(!fixes.length) ul.innerHTML='<li class=note>Draft already uses every lever we model. Ship it.</li>';
    for(const f of fixes){
      const li=document.createElement('li');
      const b=document.createElement('button'); b.type='button';
      b.innerHTML=f.label+' <span class=gain>+'+(f.gain*100).toFixed(1)+' pts</span>';
      b.onclick=()=>{writeForm(f.apply(readForm()));render();};
      li.appendChild(b); ul.appendChild(li);
    }
  }
  form.addEventListener('input',render); render();

  /* donor board: fictional sample campaigns, ranked by urgency x P(success) */
  const board=[
    {title:'Emergency surgery for Milo',species:'dog',need_type:'vet',goal_usd:1800,duration_days:30,photos:6,story_words:450,updates_per_week:3,followers:650,past_campaigns:2,past_success_rate:0.4,urgency:3,share_channels:4,has_video:1,matching_sponsor:1,weekend_launch:0,raised:940},
    {title:'A month of food for 40 cats',species:'cat',need_type:'food',goal_usd:600,duration_days:21,photos:5,story_words:300,updates_per_week:2,followers:2400,past_campaigns:9,past_success_rate:0.78,urgency:1,share_channels:3,has_video:0,matching_sponsor:0,weekend_launch:1,raised:410},
    {title:'Rescue van repairs',species:'other',need_type:'rescue',goal_usd:2500,duration_days:45,photos:3,story_words:200,updates_per_week:1,followers:900,past_campaigns:4,past_success_rate:0.5,urgency:2,share_channels:2,has_video:0,matching_sponsor:0,weekend_launch:0,raised:300},
    {title:'Kitten milk replacer fund',species:'cat',need_type:'food',goal_usd:350,duration_days:14,photos:6,story_words:380,updates_per_week:3,followers:5200,past_campaigns:15,past_success_rate:0.87,urgency:2,share_channels:4,has_video:1,matching_sponsor:1,weekend_launch:1,raised:265},
  ];
  function renderBoard(){
    const ranked=[...board].map(c=>({...c,score:(c.urgency+1)*predict(c).p}))
      .sort((a,b)=>b.score-a.score);
    $('campaigns').innerHTML=ranked.map((c,i)=>{
      const pct=Math.min(100,Math.round(100*c.raised/c.goal_usd));
      return `<article class=camp><h4>${c.title}</h4>
      <p class=meta>${c.need_type} · ${c.species} · urgency ${c.urgency}/3${c.matching_sponsor?' · gifts matched 2x':''}<br>
      Model: ${Math.round(predict(c).p*100)}% chance to reach goal</p>
      <div class=bar><div style="width:${pct}%"></div></div>
      <p class=meta>$${c.raised.toLocaleString()} of $${c.goal_usd.toLocaleString()} (${pct}%)</p>
      <button class=donate data-i="${board.indexOf(board.find(b=>b.title===c.title))}">Donate $10 (simulated)</button></article>`;
    }).join('');
    document.querySelectorAll('.donate').forEach(btn=>btn.onclick=()=>{
      const c=board[parseInt(btn.dataset.i,10)];
      const gift=c.matching_sponsor?20:10; c.raised+=gift;
      $('donation-log').textContent=`Simulated gift recorded: $10 to "${c.title}"${c.matching_sponsor?' + $10 matching sponsor = $20':''}. No real payment processed.`;
      renderBoard();
    });
  }
  renderBoard();
  $('publish').onclick=()=>{
    const c=readForm();
    board.unshift({...c,raised:0});
    $('donation-log').textContent=`"${c.title}" published to the donor board (simulated). Model score: ${Math.round(predict(c).p*100)}%.`;
    renderBoard();
    document.getElementById('board').scrollIntoView({behavior:'smooth'});
  };
}
