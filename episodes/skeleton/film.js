// Walking skeleton (P2): two of our characters, one walks in and talks, one reacts.
const LT={L:[.7,-.55],warm:'255,214,150',amb:'#5a3a7a',am:.55,wm:.4,rim:5,sh:[-1.1,.32,.5,7],shc:'#2a1c4a'};
SCN.push({a:0,z:10,draw(t){
  // Coordinates are canvas pixels, so film.json must stay 1920x1080. Push in after the greeting lands.
  const g=900,k=.95,cam={x:KF(t,[[0,800],[3.4,800],[5.2,1000,eo]]),y:640,
    z:KF(t,[[0,1],[3.4,1],[5.2,1.1,eo]])};
  b.fillStyle=LG(b,0,0,0,900,[[0,'#cfe0e4'],[1,'#f6e3c0']]);BIG(b);
  sv();VIEW(cam.x,cam.y,cam.z);
  solid(poly([[-900,g-60],[2900,g-60],[2900,1700],[-900,1700]]),LG(b,0,g-60,0,1300,[[0,'#d9b98a'],[1,'#8a6a4e']]));
  const d=KF(t,[[0,0],[3,520,lin],[3.3,550,eo]]);
  const P=goer({c:'amara',x:250+d,g,k,d,S:110,am:1-P0(t,3,3.3)});
  if(t>3.4){P.v='34';P.hip=[800,g-165*k];P.feet=[[765,g],[835,g]];P.hands=[ARM([12,10]),ARM([KF(t,[[3.4,12],[3.6,-6],[3.95,135,back],[8,135],[8.5,12]]),25])];P.armTop=t>3.8&&t<8.2;
    P.face=t<7?(Math.floor(t/.25)%2?'talk':'smile'):'smile'}
  const Q=stand({c:'tunde',x:1300,g,k,v:'34',fl:1,t});
  Q.face=t<1?'blink':t<3.6?'smile':t<7?'shock':'joy';Q.head=[0,7*pul(t,3.6)];
  man(Q,k,g,LT);man(P,k,g,LT);rs();vg(.25,'#3a2440');
}});
CUE(3.4,'cloth_move',.6,-.2);
