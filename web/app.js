const $ = s => document.querySelector(s);
const fmt = n => Number(n || 0).toLocaleString('ko-KR');
const pct = n => Number(n || 0).toFixed(2) + '%';
function parseCSV(text){
 const rows=[];let row=[],cell='',quoted=false;
 for(let i=0;i<text.length;i++){const ch=text[i],next=text[i+1];
  if(ch==='"'&&quoted&&next==='"'){cell+='"';i++}
  else if(ch==='"')quoted=!quoted;
  else if(ch===','&&!quoted){row.push(cell);cell=''}
  else if((ch==='\n'||ch==='\r')&&!quoted){if(ch==='\r'&&next==='\n')i++;row.push(cell);cell='';if(row.some(v=>v!==''))rows.push(row);row=[]}
  else cell+=ch;
 }
 if(cell||row.length){row.push(cell);rows.push(row)}
 const [headers,...body]=rows;return body.map(values=>Object.fromEntries(headers.map((h,i)=>[h,values[i]??''])));
}
const safe = s => String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
let industries=[],survival=[];
function renderSummary(){
 const t=industries.find(x=>x.name==='전체');if(!t)return;
 $('#total').textContent=fmt(t.filings);$('#over1').textContent=fmt(t.count1);$('#over1rate').textContent='전체 대비 '+pct(t.rate1);
 $('#over3').textContent=fmt(t.count3);$('#over3rate').textContent='전체 대비 '+pct(t.rate3);$('#over5').textContent=fmt(t.count5);$('#over5rate').textContent='전체 대비 '+pct(t.rate5);
}
function renderTable(){
 const sort=$('#sort').value,q=$('#search').value.trim().toLowerCase();
 const rows=industries.filter(x=>x.name!=='전체'&&x.name.toLowerCase().includes(q)).sort((a,b)=>b[sort]-a[sort]);
 $('#industryRows').innerHTML=rows.map((r,i)=>`<tr><td class="rank">${i+1}</td><td>${safe(r.name)}</td><td>${fmt(r.filings)}</td><td>${fmt(r.count1)}</td><td class="rate">${pct(r.rate1)}</td><td>${pct(r.rate3)}</td><td>${pct(r.rate5)}</td></tr>`).join('')||'<tr><td colspan="7">검색 결과가 없습니다.</td></tr>';
}
function renderSurvival(){
 $('#survivalRows').innerHTML=survival.map(r=>{const c=r['매핑신뢰도'];return `<tr><td>${safe(r['산업대분류(KSIC11)'])}</td><td>${pct(r['1년생존율_2023신생_2024까지%'])}</td><td>${pct(r['5년생존율_2019신생_2024까지%'])}</td><td>${safe(r['국세청업태16_대응'])}</td><td><b>${safe(c)}</b></td></tr>`}).join('');
}
function renderChart(){
 const svg=$('#scatter'),rows=industries.filter(x=>x.name!=='전체'),W=900,H=450,L=75,R=30,T=25,B=65,pw=W-L-R,ph=H-T-B;
 const maxX=Math.max(10,Math.ceil(Math.max(...rows.map(r=>r.rate1))/10)*10),maxY=Math.max(...rows.map(r=>r.count1))*1.13;
 const x=v=>L+v/maxX*pw,y=v=>T+ph-v/maxY*ph;let s='';
 for(let i=0;i<=4;i++){let xv=maxX*i/4,yv=maxY*i/4;s+=`<line class="axis" x1="${x(xv)}" y1="${T}" x2="${x(xv)}" y2="${T+ph}"/><text class="axis-label" x="${x(xv)}" y="${T+ph+23}" text-anchor="middle">${xv.toFixed(0)}%</text><line class="axis" x1="${L}" y1="${y(yv)}" x2="${L+pw}" y2="${y(yv)}"/><text class="axis-label" x="${L-10}" y="${y(yv)+4}" text-anchor="end">${fmt(Math.round(yv))}</text>`}
 s+=`<text class="axis-label" x="${L+pw/2}" y="${H-8}" text-anchor="middle">사업소득 1억 원 초과 비율</text><text class="axis-label" transform="translate(17 ${T+ph/2}) rotate(-90)" text-anchor="middle">1억 원 초과 신고 건수</text>`;
 const maxF=Math.max(...rows.map(r=>r.filings));
 rows.forEach(r=>{const cx=x(r.rate1),cy=y(r.count1),rad=5+Math.sqrt(r.filings/maxF)*18,dx=r.rate1>maxX*.75?-8:8,anchor=dx<0?'end':'start';s+=`<circle class="point" cx="${cx}" cy="${cy}" r="${rad}"><title>${safe(r.name)} · ${pct(r.rate1)} · ${fmt(r.count1)}건</title></circle><text class="point-label" x="${cx+dx}" y="${cy-8}" text-anchor="${anchor}">${safe(r.name.replace(/업$/,''))}</text>`});
 svg.innerHTML=s;
}
async function load(){
 try{
  const [a,b]=await Promise.all([fetch('../data/industry_income_2024.csv'),fetch('../data/survival_by_industry_2024.csv')]);
  if(!a.ok||!b.ok)throw new Error('CSV request failed');
  const [at,bt]=await Promise.all([a.text(),b.text()]);
  industries=parseCSV(at).map(r=>({name:r['업태'],filings:Number(r['전체건수']),count1:Number(r['1억초과']),rate1:Number(r['1억초과비율%']),count3:Number(r['3억초과']),rate3:Number(r['3억초과비율%']),count5:Number(r['5억초과']),rate5:Number(r['5억초과비율%'])}));
  survival=parseCSV(bt);renderSummary();renderTable();renderSurvival();renderChart();
 }catch(e){console.error(e);$('#industryRows').innerHTML='<tr><td colspan="7">데이터를 불러오지 못했습니다. 저장소 루트에서 로컬 서버를 실행해 주세요.</td></tr>'}
}
$('#sort').addEventListener('change',renderTable);$('#search').addEventListener('input',renderTable);load();