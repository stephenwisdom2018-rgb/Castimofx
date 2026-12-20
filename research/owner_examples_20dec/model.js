const {chromium}=require('/opt/node-tools/node_modules/playwright');
const ink='#1f2328',q='#6b7280',edge='#4b5563',grid='#d1d5db',up='#16a34a',down='#dc2626',acc='#2563eb',amb='#d97706';
const T=(x,y,s,o={})=>`<text x="${x}" y="${y}" font-size="${o.fs||13}" font-weight="${o.b?700:400}" fill="${o.c||ink}" text-anchor="${o.a||'middle'}">${s}</text>`;
const dot=(x,y,c,r=5)=>`<circle cx="${x}" cy="${y}" r="${r}" fill="${c}"/>`;
const L=(x1,y1,x2,y2,c,d='',w=1.3)=>`<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${c}" stroke-width="${w}" ${d?`stroke-dasharray="${d}"`:''}/>`;
const path=(p)=>`<polyline points="${p.map(a=>a.slice(0,2).join(',')).join(' ')}" fill="none" stroke="${edge}" stroke-width="2.3" stroke-linejoin="round"/>`;
const rsi=(p,y0)=>{ // highs -> 68+, lows -> 32-
  const pts=p.map((a,i)=>[a[0], a[2]==='h'?y0+8:a[2]==='l'?y0+92:y0+50]);
  return `<rect x="20" y="${y0-10}" width="720" height="120" rx="8" fill="none" stroke="${grid}"/>`+L(20,y0+15,740,y0+15,edge,'3 3')+L(20,y0+85,740,y0+85,edge,'3 3')+
  T(30,y0+11,'68',{a:'start',fs:11,c:q})+T(30,y0+100,'32',{a:'start',fs:11,c:q})+T(730,y0+55,'RSI 14',{a:'end',fs:11,b:1})+
  `<polyline points="${pts.map(a=>a.join(',')).join(' ')}" fill="none" stroke="${acc}" stroke-width="1.5"/>`;};
const box=(y,lines)=>`<rect x="20" y="${y}" width="720" height="${lines.length*22+18}" rx="8" fill="#f6f7f9" stroke="${grid}"/>`+lines.map((s,i)=>T(36,y+26+i*22,s,{a:'start',fs:12.5})).join('');
const svg=(h,b)=>`<svg xmlns="http://www.w3.org/2000/svg" width="760" viewBox="0 0 760 ${h}" font-family="Arial,sans-serif"><rect width="760" height="${h}" fill="#fff"/>${b}</svg>`;

// MODEL 1: G1 broken straight away -> G2
const p1=[[40,390,'l'],[85,290,'h'],[120,340,'l'],[165,240,'h'],[200,300,'l'],[250,150,'h'],[305,330,'l'],[345,280,'h'],[400,380,'l'],[445,310,'h'],[490,410,'l'],[515,388,'h'],[540,430,'l'],[562,400,'h'],[590,450,'l'],[615,415,'h'],[645,465,'l'],[672,415,'x'],[730,300,'x']];
const m1=svg(860,`
${T(24,30,'MODEL 1 — G1 broken straight away: buy below G2',{fs:16,b:1,a:'start'})}
${T(24,50,'XAUUSD M1 · RSI 14 (68 / 32) · sell = the same picture upside down · Castimofx.com',{fs:11.5,c:q,a:'start'})}
${L(200,300,330,300,down,'3 3')}${T(250,318,'E',{fs:11,c:down})}
${L(305,330,380,330,q,'4 4')}
${L(400,380,740,380,acc,'6 4',1.8)}${T(744,384,'G2',{fs:12,c:acc,a:'start',b:1})}
<rect x="470" y="383" width="200" height="95" rx="6" fill="${amb}" fill-opacity="0.08" stroke="${amb}" stroke-dasharray="4 3"/>
${T(570,500,'waiting zone: lower highs, NO trade',{fs:11.5,c:amb})}
${L(615,415,700,415,up,'5 4',1.8)}
${path(p1)}
${p1.slice(0,17).map(a=>dot(a[0],a[1],a[2]==='l'?up:ink)).join('')}
${dot(672,415,up,9)}<circle cx="730" cy="300" r="6" fill="none" stroke="${up}" stroke-width="2"/>
${T(40,412,'A',{b:1})}${T(85,278,'B',{b:1})}${T(120,362,'C',{b:1})}${T(165,228,'D',{b:1})}${T(200,322,'',{})}${T(250,138,'F',{b:1})}
${T(292,352,'G1',{b:1})}${T(305,368,'sweeps E',{fs:11,c:q})}
${T(345,268,'retest',{fs:11,c:q})}${T(345,254,'no high swept',{fs:11,c:q})}
${T(400,402,'G2',{b:1,c:acc})}${T(400,418,'G1 broken first',{fs:11,c:q})}
${T(445,298,'retest',{fs:11,c:q})}
${T(615,404,'H',{b:1})}${T(645,488,'I',{b:1})}
${T(745,402,'BUY: H broken',{b:1,c:up,a:'end'})}
${T(518,376,'lower',{fs:10.5,c:q})}${T(562,390,'lower',{fs:10.5,c:q})}
${rsi(p1.slice(0,17).concat([[672,0,'m']]),560)}
${box(700,['1. A to F staircase: buy bias. Price comes down from F and sweeps E: that low is G1.',
'2. Price breaks G1 BEFORE it gets back to F or breaks any high: G1 is dead. The next low is G2.',
'3. Price may retest up. When it comes back below G2, the buy can only happen down there.',
'4. Below G2 let price do anything, for hours. Lower highs that never break = no trade.',
'5. A real swing high H (RSI 68), a low I (RSI 32), then a wick breaks H: BUY.'])}
`);

// MODEL 2: G1 holds -> sell above F, later buy below G1
const p2=[[40,390,'l'],[85,300,'h'],[120,345,'l'],[165,255,'h'],[200,310,'l'],[250,180,'h'],[300,330,'l'],[360,150,'h'],[392,205,'l'],[425,135,'h'],[455,205,'x'],[520,385,'l'],[552,350,'h'],[585,380,'l'],[612,355,'h'],[645,400,'l'],[672,355,'x'],[730,240,'x']];
const m2=svg(880,`
${T(24,30,'MODEL 2 — G1 holds: sell above F, then buy below G1',{fs:16,b:1,a:'start'})}
${T(24,50,'XAUUSD M1 · RSI 14 (68 / 32) · both trades live at the same time · Castimofx.com',{fs:11.5,c:q,a:'start'})}
${L(200,310,320,310,down,'3 3')}${T(250,328,'E',{fs:11,c:down})}
${L(250,180,740,180,down,'6 4',1.8)}${T(744,184,'F',{fs:12,c:down,a:'start',b:1})}
${L(300,330,740,330,acc,'6 4',1.8)}${T(744,334,'G1',{fs:12,c:acc,a:'start',b:1})}
${L(392,205,470,205,down,'5 4',1.8)}
${L(612,355,700,355,up,'5 4',1.8)}
${path(p2)}
${p2.slice(0,10).map(a=>dot(a[0],a[1],a[2]==='l'?up:ink)).join('')}${p2.slice(11,16).map(a=>dot(a[0],a[1],a[2]==='l'?up:ink)).join('')}
${dot(455,205,down,9)}${dot(672,355,up,9)}<circle cx="730" cy="240" r="6" fill="none" stroke="${up}" stroke-width="2"/>
${T(40,412,'A',{b:1})}${T(85,288,'B',{b:1})}${T(120,367,'C',{b:1})}${T(165,243,'D',{b:1})}${T(250,168,'F',{b:1})}
${T(300,352,'G1',{b:1,c:acc})}${T(300,368,'sweeps E',{fs:11,c:q})}
${T(360,138,'above F',{fs:11,c:q})}${T(392,225,'low',{fs:11,c:q})}${T(425,123,'high',{fs:11,c:q})}
${T(470,200,'SELL: low broken',{b:1,c:down,a:'start'})}
${T(560,250,'sell target: back to G1',{fs:11,c:q,a:'start'})}
${T(520,407,'below G1',{fs:11,c:q})}
${T(612,343,'H',{b:1})}${T(645,422,'I',{b:1})}
${T(745,385,'BUY: H broken',{b:1,c:up,a:'end'})}
${rsi(p2.slice(0,10).concat([[455,0,'m']]).concat(p2.slice(11,16)).concat([[672,0,'m']]),560)}
${box(700,['1. A to F staircase. Price sweeps E: that low is G1.',
'2. Price goes back UP first (to F, or breaks a high) without breaking G1: G1 stays valid.',
'3. Above F: a low, a higher high, then a wick breaks that low: SELL (target: back to G1).',
'4. The buy below G1 stays in memory while the sell runs. Price can form other structures.',
'5. When price comes back below G1: real swing high H, low I, wick breaks H: BUY.',
'6. If G1 had broken first, G1 would be dead and the buy would move below G2 (Model 1).'])}
`);
(async()=>{const b=await chromium.launch();const p=await b.newPage({deviceScaleFactor:2});
for(const[k,s]of [['model1',m1],['model2',m2]]){await p.setContent(`<body style="margin:0">${s}</body>`);await (await p.$('svg')).screenshot({path:k+'.png'});}
await b.close();})();
