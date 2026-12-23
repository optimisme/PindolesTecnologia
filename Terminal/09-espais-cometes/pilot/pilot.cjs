// Píndoles de Tecnologia · Terminal 09. Coordenades de dibuix en píxels Full HD.
const {createCanvas, Path2D}=require('./build/node_modules/@napi-rs/canvas')
const fs=require('node:fs'), {spawn}=require('node:child_process'), {once}=require('node:events')
process.chdir(__dirname)
const {S,clips,duration}=require('./build/pla.json')
const W=1920,H=1080,canvas=createCanvas(W,H),ink='#16203b',paper='#fff9eb',blue='#254ddc',
  yellow='#ffcc40',red='#ff704e',lime='#79efc6',mint='#0a785e',pale='#b9ccff',white='#fffef9'
let c=canvas.getContext('2d'),t
const clamp=x=>Math.min(1,Math.max(0,x)), smooth=x=>clamp(x)**2*(3-2*clamp(x))
const ease=(a,d=.42)=>smooth((t-a)/d), age=k=>t-S[k], wave=(p=1)=>Math.sin(t*2.7+p)
function pop(a,d=.42){let p=clamp((t-a)/d)-1;return 1+2.55*p**3+1.55*p*p}
function at(x,y,s,r,fn){
  if(s<.002)return
  c.save();c.translate(x,y);c.rotate(r);c.scale(s,s);fn();c.restore()
}
function style(color,b,w=6){
  if(color){c.fillStyle=color;c.fill()}
  if(b){c.strokeStyle=b;c.lineWidth=w;c.stroke()}
}
function rect(x,y,w,h,r,b,l=null,lw=6){
  c.beginPath();c.roundRect(x,y,w,h,r);style(b,l,lw)
}
function oval(x,y,a,b,f,l=null,lw=6){
  c.beginPath();c.ellipse(x,y,a,b,0,0,Math.PI*2);style(f,l,lw)
}
function path(d,f,l=null,w=6){
  let p=new Path2D(d)
  if(f){c.fillStyle=f;c.fill(p)}
  if(l){c.lineWidth=w;c.strokeStyle=l;c.stroke(p)}
}
const line=(x,y,X,Y,b=ink,w=6)=>path('M'+x+' '+y+' L'+X+' '+Y,null,b,w)
function font(size,face){
  c.font=(face==='mono'?'bold '+size+'px Menlo':face==='heavy'?size+'px "Arial Black"':(face||700)+' '+size+'px "Avenir Next"')
}
function txt(str,x,y,size,color=ink,face=700,align='center',max=1800){
  font(size,face); c.textAlign=align;c.textBaseline='middle';c.fillStyle=color
  c.fillText(str,x,y,max)
}
function wide(str,size,face){font(size,face);return c.measureText(str).width}
function sticker(x,y,w,h,color,r=28,depth=9){
  rect(x-w/2+depth,y-h/2+depth,w,h,r,ink,ink,5)
  rect(x-w/2,y-h/2,w,h,r,color,ink,5)
}
function label(str,x,y,b=yellow,r=-.035,s=1,size=40){
  at(x,y,s,r,()=>{sticker(0,0,wide(str,size,800)+72,size+40,b,19,6);txt(str,0,1,size,b===blue?white:ink,800)})
}
function spark(x,y,s,col=yellow){
  at(x,y,s*(.94+.08*wave(x)),.08*wave(x),()=>path('M0 -48 Q5 -6 37 0 Q4 5 0 48 Q-6 7 -37 0 Q-6 -4 0 -48Z',col,ink,4))
}
function rays(x,y,s=1){
  at(x,y,s,0,()=>{line(0,-26,0,-72,ink,9);line(-27,-15,-54,-49,ink,9);line(27,-15,54,-49,ink,9)})
}
function tick(x,y,s=1,good=true){
  at(x,y,s,0,()=>{oval(0,0,44,44,good?lime:red,ink,5)
    path(good?'M-21 0 L-5 17 L24 -17':'M-16 -16 L16 16 M-16 16 L16 -16',null,ink,10)})
}
function portrait(ona,talk){
  oval(0,0,66,66,ona?yellow:pale,ink,5)
  if(ona)rect(-46,-49,91,93,35,blue,ink,5)
  path('M-40 51 Q-35 22 0 22 Q35 22 40 51 Q0 77 -40 51',ona?red:lime,ink,4)
  rect(-35,-44,70,82,32,ona?'#ffbf95':'#e79b67',ink,4)
  path(ona?'M-39 -2 Q-48 -57 0 -54 Q39 -55 40 -16 Q18 -9 3 -32 Q-4 -9 -39 -2Z':
    'M-34 -8 Q-58 -36 -30 -42 Q-34 -62 -7 -53 Q14 -67 24 -51 Q50 -48 34 -13 L19 -30 Q-2 -18 -27 -22Z',ona?blue:ink,ink,4)
  if(!ona){for(let h of [-1,1])oval(h*17,-2,14,13,'#fff2d6',ink,4);line(-3,-3,3,-3,ink,4)}
  for(let h of [-1,1])oval(h*16,-1,3.8,Math.sin(t*2.9)>.992?1:6,ink)
  if(talk && wave(4*t)>.05)oval(0,19,8,6,ink)
  else path('M-9 16 Q0 25 9 16',null,ink,4)
}
function subtitles(){
  let a=clips.find(o=>t>=o.start-.08 && t<=o.end+Math.min(.33,o.pause*.69))
  if(!a)return
  let ona=a.voice==='ona', y=954
  at(960,y+13*(1-ease(a.start-.08,.21)),1,0,()=>{
    rect(-810,-77,1620,154,77,white,ink,5)
    at(-726,0,1,0,()=>portrait(ona,t<a.end))
    txt(ona?'ONA':'PAU',-590,1,33,ona?blue:mint,800)
    line(-523,-36,-523,36,'#c9cbda',4)
    let rows=[a.text], size=46
    if(wide(a.text,size,600)>1230){
      let words=a.text.split(' '),p=1,v=1e5
      for(let j=1;j<words.length;j++){
        let left=words.slice(0,j).join(' '),right=words.slice(j).join(' ')
        let n=Math.abs(left.length-right.length)-(/[.?!,]$/.test(left)?15:0)+(/ (i|de|a|el|les|la|que|per|un|una|hi|ho|del|dels)$/.test(left)?13:0)
        if(n<v){v=n;p=j}
      }
      rows=[words.slice(0,p).join(' '),words.slice(p).join(' ')]
    }
    rows.forEach((row,i)=>txt(row,135,(i-(rows.length-1)/2)*57+1,size,ink,600,'center',1235))
  })
}
function folder(x,y,name,col=yellow,s=1,r=0,mood='happy',photo=false){
  at(x,y+5*wave(x*.01),s,r,()=>{
    oval(4,156,185,15,'#15274c20')
    path('M-195 -85 Q-195 -121 -163 -121 H-63 L-27 -85 H160 Q193 -85 193 -49 V105 Q193 138 162 138 H-161 Q-195 138 -195 105Z',col,ink,8)
    if(photo) postcard(12,-96,.55,.09,name.includes('París'))
    else {rect(-175,-66,350,137,19,white,ink,6);line(-149,-45,60,-45,pale,6)}
    path('M-202 -15 Q-205 -43 -174 -43 H174 Q205 -43 202 -15 L189 111 Q187 140 156 140 H-156 Q-187 140 -189 111Z',col,ink,8)
    line(-176,-24,-133,-24,'#ffffff95',7)
    for(let i of [-1,1]){
      let h=Math.sin(t*2.1+x)>.982?2:15
      oval(i*42,8,8,h,ink); oval(i*67,27,13,6,'#a32a4440')
    }
    if(mood==='wow') oval(0,23,11,14,ink)
    else path('M-17 17 Q0 41 17 17',null,ink,7)
    txt(name,0,85,49,ink,'mono','center',350)
  })
}
function postcard(x,y,s,r,paris=false){
  at(x,y,s,r,()=>{
    sticker(0,0,478,398,white,12,10)
    c.save();rect(-212,-172,424,285,3,paris?'#ffb99e':'#8fc9fa');c.clip()
    oval(96,-93,53,53,yellow)
    for(let [a,b] of [[-170,-95],[127,-41]]){
      rect(a,b,85,16,8,white);oval(a+36,b,21,16,white)
    }
    for(let j=-5;j<=5;j++){
      rect(j*49-30,4+12*Math.sin(j*3),56,101,0,'#eef2dc',ink,4)
      oval(j*50,88,48,38,mint,ink,4)
    }
    if(paris){
      path('M0 -159 Q-7 -26 -111 87 H-58 Q0 -11 58 87 H111 Q7 -26 0 -159Z',blue,ink,6)
      for(let [a,b] of [[-59,32],[17,69]])rect(-b,a,b*2,12,3,yellow,ink,4)
      line(0,-170,0,-129)
    }else{
      path('M-172 91 V-32 Q-126 -97 47 -99 L53 -56 Q135 -50 163 -22 V91Z','#ff9359',ink,6)
      for(let j=-4;j<=4;j++){
        let y=17+j*j*.77
        rect(j*36-10,y,21,70,11,ink)
        rect(j*36-10,y-45,21,35,10,ink)
        if(j>=-3&&j<2)rect(j*36-10,y-95,21,35,10,ink)
      }
      line(-166,13,159,13,ink,5);line(-117,-39,45,-45,ink,5)
    }
    rect(-214,86,430,39,0,lime,ink,5);c.restore()
    txt(paris?'PARÍS':'ROMA',0,157,48,ink,800)
  })
}
const bg=createCanvas(W,H)
function paperBase(){
  let prev=c;c=bg.getContext('2d');c.fillStyle=paper;c.fillRect(0,0,W,H)
  for(let i=0;i<1921;i+=54)line(i,0,i,H,'#dfe5e4',1.45)
  for(let j=0;j<1081;j+=54)line(0,j,W,j,'#dfe5e4',1.45)
  c.lineCap='round';c.lineJoin='round'
  at(110,77,1,-.65,()=>{rect(-43,-20,86,40,20,white,ink,5);path('M0 -20 H23 A20 20 0 0 1 23 20 H0Z',red,ink,5);line(10,-10,21,-10,white,4)})
  txt('Píndoles de Tecnologia',174,77,36,ink,800,'left')
  txt('TERMINAL  /  09',1390,77,30,blue,'mono')
  line(1582,55,1582,97,ink,3)
  txt('Espais i cometes',1854,77,32,ink,700,'right')
  c=prev
}
paperBase()
function title(str,y=199,s=82){
  txt(str,960,y,s,ink,'heavy','center',1710)
}
function terminal(cmd,y,{x=960,size=85,w=1380,focus=[],cursor=false,scale=1,anchor=cmd,bar=true}={}){
  let cw=wide('0',size,'mono'), start=x-anchor.length*cw/2+cw*.6
  at(x,y,scale,0,()=>{
    let h=size+105
    rect(-w/2+9,-h/2+12,w,h,34,blue,ink,5)
    rect(-w/2,-h/2,w,h,34,ink,ink,5)
    let a=start-x
    txt('$',a-1.42*cw,0,size*.9,pale,'mono')
    for(let i=0;i<cmd.length;i++){
      let color=i<cmd.indexOf(' ')?lime:white
      if(focus.includes(i))color=yellow
      if(cmd===quoted && (i===6||i===17)){
        let progress=pop(S.cometes+3.46+(i===17?.36:0),.32)
        at(a+(i+.5)*cw,-40*(1-progress),progress,0,()=>txt('"',0,0,size,yellow,'mono'))
        continue
      }
      if(focus.includes(i)&&cmd[i]===' '){
        rect(a+i*cw+2,-size*.58,cw-4,size*1.17,8,yellow)
        path('M'+(a+i*cw+9)+' 9 v10 h'+(cw-18)+' v-10',null,ink,5)
      }else txt(cmd[i],a+(i+.5)*cw,0,size,color,'mono')
    }
    if(cursor && t%1<.63)rect(a+cmd.length*cw+8,-size*.54,7,size*1.1,2,yellow)
  })
  return i=>start+i*cw
}
function bracket(x1,x2,y,col=blue){
  path('M'+x1+' '+y+' v24 h'+(x2-x1)+' v-24 M'+((x1+x2)/2)+' '+(y+24)+' v28',null,col,8)
}
function timer(k,y=790){
  let o=clips.find(c=>c.key===k)
  if(t<o.end || t>o.end+o.pause)return
  let v=1-(t-o.end)/o.pause
  for(let i=0;i<3;i++)oval(886+74*i,y,19,19,i<v*3?yellow:white,ink,5)
}
function typed(cmd,start,step){return cmd.slice(0,Math.max(0,1+Math.floor((t-start)/step)))}
const plain='mkdir Fotos Roma', quoted='mkdir "Fotos Roma"'
function intro(){
  if(t<S.nom+.3){
    let u=ease(S.nom-.26,.56)
    at(636-1250*u,456,1,-.042,()=>{
      path('M-399 141 Q-70 102 383 130',null,yellow,94)
      txt('Espais i',0,-93,160,ink,'heavy')
      txt('cometes',0,80,170,blue,'heavy')
      label('TERMINAL  /  09',-163,-263,yellow,-.04,pop(0),34)
    })
    postcard(1410-450*u,402-125*u,.98-.28*u,.12-.18*u+.025*wave(),false)
    if(u<.5){
      spark(1130,211,.9,red);spark(1757,387,1.18);spark(1220,690,.8,blue)
      path('M353 698 Q528 779 826 686 M778 676 L835 684 L800 728',null,ink,9)
    }
  }else if(t<S.alto){
    postcard(960,277,.7,-.06+.02*wave())
    spark(690,245,.75);spark(1230,330,.68,red)
  }
  if(t>=S.nom){
    let u=ease(S.alto,.4),y=590-u*178
    terminal(typed(plain,S.nom+.45,.094),y,{anchor:plain,cursor:t<S.alto,scale:pop(S.nom)})
    if(t<S.alto){label('crear carpetes',640,782,lime,-.03,pop(S.nom+1.1));return}
    if(t<S.pregunta){
      title('Abans de prémer retorn…',203,75)
      at(960,675,pop(S.alto+.32),-.04,()=>{
        sticker(0,0,354,121,yellow,28,12);txt('retorn',-43,0,48,ink,'mono')
        path('M112 -21 V8 H66 M85 -10 L66 8 L85 26',null,ink,7)
      })
    }else if(t<S.sorpresa-.14){
      title('Quantes carpetes?',199,86)
      label('Una',704,661,yellow,-.04,pop(S.pregunta+.34),65)
      label('Dues',1216,661,pale,.04,pop(S.pregunta+.55),65)
      txt('o',960,663,56,ink,800);timer('tria')
    }else{
      title('Dues carpetes!',199)
      folder(653,669,'Fotos',yellow,.95*pop(S.sorpresa-.14),-.04,'wow')
      folder(1267,669,'Roma',pale,.95*pop(S.sorpresa+.08),.04,'wow')
      spark(375,641,.68,red);spark(1532,600,.73)
    }
  }
}

function split(){
  let u=ease(S.separa+.72,.73),v=ease(S.rep+1.87,.36)
  const h=t<S.separa?'Què hi ha entre els dos mots?':t<S.junt?'Dos noms, dues carpetes':'I si volem un sol nom?'
  title(h,197,72)
  let pos=terminal(plain,392,{focus:[11],size:99,w:1470})
  let mid=pos(11.5)
  if(t<S.separa+.72){
    at(mid,523,pop(S.espai+.17),0,()=>{
      path('M0 121 Q-8 71 0 0 L-30 38 M0 0 L30 38',null,blue,10)
      label('un espai',0,197,yellow,-.04,1,55)
    })
  }else{
    for(let i=0;i<2;i++){
      let a=i?pos(14):pos(8.5),x=a*(1-u)+(i?1330:594)*u
      let col=i?pale:yellow
      path('M'+a+' 535 Q'+a+' 561 '+x+' 601',null,blue,7)
      if(v<1)label(i?'Roma':'Fotos',x,660,col,0,1-v,55)
      if(v>0)folder(x,674,i?'Roma':'Fotos',col,.94*pop(S.rep+1.87+i*.22),i?.035:-.035)
    }
    if(t<S.rep+1.87)txt('2 arguments',960,787,47,blue,800)
    if(t>S.junt)txt('?',960,678,112,blue,'heavy')
  }
}
function join(){
  const q=S.cometes+3.46, win=t>S.una-.18
  title(win?'Una sola carpeta':t<q-.32?'Tornem a començar':'Un sol argument',197,78)
  if(t<q-.32){
    terminal(plain,401)
    label('Carpeta de prova buida',960,683,pale,-.015,pop(S.cometes+.23),50)
    return
  }
  const pos=terminal(quoted,400,{size:96,w:1480,focus:t>=S.dins?[6,12,17]:[6,17]})
  if(!win){
    for(let i=0;i<2;i++){
      let x=pos(i?17.5:6.5)
      at(x,536,pop(q+i*.36),0,()=>path('M0 66 V0 M-19 24 L0 0 L19 24',null,blue,9))
    }
    if(t>=q+.42)bracket(pos(7),pos(17),618)
    label(t<S.dins?'cometes dobles':'Fotos Roma',pos(12),758,yellow,-.02,pop(q+.42),50)
  }else{
    let u=ease(S.fora-.16,.48)
    folder(960,681,'Fotos Roma',yellow,1.03*pop(S.una-.18),-.035)
    tick(1165,597,pop(S.una+.27))
    spark(614,662,.9,blue);spark(1284,745,.73,red)
    if(u>0){
      at(1504,666,u,.038,()=>{
        path('M-136 23 Q-166 12 -233 44 M-213 10 L-236 44 L-192 51',null,blue,7)
        txt('El nom va',28,-21,40,blue,800);txt('sense cometes',28,32,40,blue,800)
      })
    }
  }
}

function enter(){
  let answer=t>=S.resposta-.04,fail=t>=S.error-.15,ok=t>=S.cd
  title(!answer?'Com hi entrem?':ok?'Ja som a dins!':fail?'Massa arguments':'La segona!',191,78)
  if(ok){
    terminal('cd "Fotos Roma"',402,{focus:[3,14]})
    if(t<S.cd+2.42){
      label('1 argument',1063,710,yellow,0,pop(S.cd+.25),49)
      bracket(763,1378,546)
    }else{
      at(960,679,pop(S.cd+2.43),0,()=>{
        sticker(0,0,1240,168,lime)
        txt('~/Fotos Roma $',0,0,66,ink,'mono')
        tick(696,0)
      })
    }
    return
  }
  for(let i=0;i<2;i++){
    let y=i?639:384, s=pop(S.entrada+.23*i)
    if(fail&&i)continue
    terminal(i?'cd "Fotos Roma"':'cd Fotos Roma',y,{size:72,w:1150,scale:s,focus:answer?(i?[3,14]:[8]):[]})
    at(253,y,s,0,()=>{oval(0,0,53,53,i?pale:yellow,ink);txt(String(i+1),0,0,56,ink,800)})
    if(answer && (i || age('resposta')>1.3))tick(1665,y,pop(S.resposta+(i?0:1.3)),!!i)
  }
  if(!answer)timer('opcio',795)
  if(fail)txt('Bash 5.2',960,803,36,blue,700)
  if(fail)at(960,662,pop(S.error-.15),0,()=>{
    sticker(0,0,1330,156,'#ffd7cb')
    txt('bash: cd: too many arguments',0,0,62,ink,'mono')
  })
}
function tab(){
  const done=age('barra')>-.16,other=age('igual')>-.04
  title(t<S.torna?'Cal escriure tot el nom?':done?'Una barra davant de l’espai':'El truc del tabulador',193,71)
  if(t<S.torna){terminal('cd "Fotos Roma"',430);label('Una drecera?',960,706,yellow,-.03,pop(S.drecera+.24),48);return}
  if(t<S.tab){
    terminal(typed('cd ..',S.torna+1.18,.12),426,{cursor:true,anchor:'cd ..'})
    txt('Puja a la carpeta superior',960,695,53,blue,800);return
  }
  const escaped='cd Fotos\\ Roma/'
  if(!done){
    terminal(typed('cd Fot',S.tab+.25,.22),406,{cursor:true,anchor:'cd Fot'})
    at(960,669+12*ease(S.barra-.31,.13),pop(S.tab+1.7),-.03,()=>{
      sticker(0,0,335,127,yellow);txt('Tab',-52,0,54,ink,'mono')
      path('M34 0 H103 M81 -22 L103 0 L81 22 M115 -28 V28',null,ink,7)
    })
    txt('Un sol nom comença per «Fot»',960,806,38,blue,700)
  }else{
    let pos=terminal(escaped,384,{focus:[8,9]})
    if(!other){
      at(pos(8.5),515,pop(S.barra+.47),0,()=>{
        path('M0 90 V0 M-24 34 L0 0 L24 34',null,blue,8)
        label('barra invertida',0,182,yellow,-.018,1,48)
      })
    }else{
      terminal('cd "Fotos Roma"',705,{focus:[3,14],scale:pop(S.igual)})
      txt('=',960,550,80,blue,'heavy')
      tick(1744,705,pop(S.igual+.6))
    }
  }
}

function variables(){
  if(t<S.variable){
    title('I les cometes simples?',190,77)
    terminal("cd 'Fotos Roma'",399,{focus:[3,14]})
    if(t>S.tambe){
      tick(1744,399,pop(S.tambe))
      folder(960,690,'Fotos Roma',yellow,pop(S.tambe+.19),.025)
    }else txt('?',960,691,153,blue,'heavy')
    return
  }
  if(t<S.dobles){
    title('Què conté la variable?',192,74)
    terminal('echo "Hola $USER"',400,{focus:[11,12,13,14,15]})
    label('$USER',708,684,yellow,-.03,pop(S.variable+.45),52)
    if(age('variable')>1.1){
      path('M902 688 H1015 M980 659 L1015 688 L980 717',null,ink,8)
      label('ona',1196,684,lime,.035,pop(S.variable+1.1),54)
    }
    return
  }
  title('Què escriu l’ordre echo?',190,74)
  for(let i=0;i<2;i++){
    let y=i?685:413,a=i?S.literal:S.dobles
    if(t<a)continue
    terminal(i?"echo 'Hola $USER'":'echo "Hola $USER"',y,{x:644,size:65,w:968,focus:[5,16],scale:pop(a)})
    if(t>a+1.1){
      path('M1179 '+y+' h97 l-26 -24 m26 24 l-26 24',null,ink,8)
      at(1533,y,pop(a+(i?1.35:1.6)),0,()=>{
        sticker(0,0,453,154,i?yellow:lime)
        txt(i?'Hola $USER':'Hola ona',0,0,54,ink,'mono')
      })
    }
  }
}
function last(){
  let end=t>=S.solucio, phase=t-S.regla
  if(!end){
    title('Dues carpetes, una ordre',196,77)
    for(let i=0;i<2;i++){
      let x=i?1298:622
      postcard(x,445,.77*pop(S.repte+i*1.65),i?.08:-.08,!!i)
      label(i?'Fotos París':'Fotos Roma',x,677,i?pale:yellow,i?.03:-.03,pop(S.repte+.16+i*1.65),46)
    }
    timer('final',805);return
  }
  title(phase<0?'Un parell per nom':phase<3.6?'A dins, part del nom':'A fora, separa els noms',192,75)
  const cmd='mkdir "Fotos Roma" "Fotos París"'
  let pos=terminal(cmd,395,{w:1730,size:74,focus:phase<0?[6,17,19,31]:phase<3.6?[12,25]:[18]})
  bracket(pos(6),pos(18)-6,511)
  bracket(pos(19),pos(32),511)
  folder(pos(12),697,'Fotos Roma',yellow,.9*pop(S.solucio+.36),-.032)
  folder(pos(25.5),697,'Fotos París',pale,.9*pop(S.solucio+.58),.032)
  if(phase>3.6){
    at(pos(18.5),527,pop(S.regla+3.61),0,()=>path('M0 70 V0 M-19 23 L0 0 L19 23',null,ink,8))
  }
  if(t>duration-2.02){
    label('Píndoles de Tecnologia',960,956,blue,-.02,pop(duration-2.02),39)
    spark(368,677,.91,red);spark(1740,650,.87)
  }
}
function frame(time){
  t=time;c.drawImage(bg,0,0);c.lineJoin='round';c.lineCap='round'
  if(t<S.espai)intro()
  else if(t<S.cometes)split()
  else if(t<S.entrada)join()
  else if(t<S.drecera)enter()
  else if(t<S.simples)tab()
  else if(t<S.repte)variables()
  else last()
  subtitles()
  rect(0,1068,W*t/duration,12,0,blue)
}
async function render(){
  const fps=30
  const p=spawn('ffmpeg',['-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgba','-s','1920x1080','-r',String(fps),'-i','-',
    '-i','build/mix.wav','-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
    '-c:v','libx264','-preset','veryfast','-crf','16','-af','loudnorm=I=-16:LRA=7:TP=-1.6','-ar','48000','-c:a','aac','-b:a','192k',
    '-movflags','+faststart','-metadata','title=Espais i cometes · Píndoles de Terminal 09','build/mostra.mp4'],{stdio:['pipe','ignore','inherit']})
  for(let i=0;i<Math.ceil(duration*fps);i++){
    frame(i/fps)
    if(!p.stdin.write(canvas.data()))await once(p.stdin,'drain')
    if(i%300===0)console.log(i/fps, new Date().toISOString())
  }
  p.stdin.end()
  if((await once(p,'close'))[0]!==0)throw Error('FFmpeg')
  fs.renameSync('build/mostra.mp4','../../output/09-espais-cometes-pilot.mp4')
}
if(process.argv[2]==='comparativa'){
  for(let i=0;i<2;i++){
    t=1;c.drawImage(bg,0,0);c.lineJoin='round';c.lineCap='round'
    label(i?'02  /  PILOT':'01  /  ORIGINAL',960,367,i?yellow:pale,-.04,1,59)
    title(i?'L’Ona i en Pau':'Una veu multilingüe',562,112)
    txt(i?'Diàleg en català':'Fragment de la lliçó publicada',960,729,56,blue,700)
    fs.writeFileSync('build/cartell'+i+'.png',canvas.toBuffer('image/png'))
  }
}else if(process.argv[2]==='video')render()
else if(process.argv[2]==='fotos'){
  let times=[1,4.7,8,14,19,22,25.6,29,32,36,38.8,40.5,46,53,58,63,67,68.6,70,74.5,78,82,86,89,92,96,101,106,114,120,124,128]
  let sheet=createCanvas(2160,Math.ceil(times.length/4)*304)
  times.forEach((v,i)=>{frame(v);sheet.getContext('2d').drawImage(canvas,i%4*540,Math.floor(i/4)*304,540,304)})
  fs.writeFileSync('build/fotos.jpg',sheet.toBuffer('image/jpeg',92))
}else{
  for(const a of process.argv.slice(2)){frame(+a);fs.writeFileSync('build/frame'+a+'.png',canvas.toBuffer('image/png'))}
}
