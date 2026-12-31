const LT={L:[.7,-.55],warm:'255,224,170',amb:'#5a3a7a',am:.45,wm:.35,rim:4,sh:[-.8,.28,.4,6],shc:'#2a1c4a'};
const IDS=['amara','tunde','mama','mama_nkechi','baba_sule','chief_bako','dayo','pa_okon'];
SCN.push({a:0,z:1,draw(t){
  b.fillStyle='#f3e4c8';BIG(b);
  IDS.forEach((c,i)=>{const x=290+(i%4)*450,g=i<4?520:1020,k=.66;man(stand({c,x,g,k,v:'34',t:0}),k,g,LT)});
}});
