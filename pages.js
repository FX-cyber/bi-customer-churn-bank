const menus = {
  Management: ["Dashboard Churn", "Analisis Nasabah", "Prediksi Churn", "Laporan"],
  CRM: ["Dashboard CRM", "Daftar Nasabah", "Risiko Churn", "Analisis Segmen", "Ekspor Data"],
  Admin: ["Dashboard Admin", "Kelola Dataset", "Kelola Model", "Kelola Pengguna"]
};
const dimensions = {
  "Negara": r => r.country,
  "Usia": r => bucket(r.age, [30,40,50,60], ["18-30","31-40","41-50","51-60","61+"]),
  "Jenis kelamin": r => r.gender,
  "Skor kredit": r => bucket(r.credit_score,[579,669,739,799],["<580","580-669","670-739","740-799","800+"]),
  "Lama nasabah": r => r.tenure,
  "Saldo": r => Number(r.balance) === 0 ? "0" : bucket(r.balance,[50000,100000,150000],["1-50 rb","50-100 rb","100-150 rb",">150 rb"]),
  "Jumlah produk": r => r.products_number,
  "Kartu kredit": r => Number(r.credit_card) ? "Punya" : "Tidak punya",
  "Keanggotaan aktif": r => Number(r.active_member) ? "Aktif" : "Tidak aktif",
  "Estimasi gaji": r => bucket(r.estimated_salary,[50000,100000,150000],["Sampai 50 rb","50-100 rb","100-150 rb",">150 rb"])
};
const columns = ["customer_id","country","gender","age","credit_score","tenure","balance","products_number","credit_card","active_member","estimated_salary","churn"];
const labels = ["ID Nasabah","Negara","Jenis Kelamin","Usia","Skor Kredit","Lama Nasabah","Saldo","Produk","Kartu Kredit","Aktif","Estimasi Gaji","Status Aktual"];
let original = [], rows = [], web = null;
const state = {role:"Management", page:"Dashboard Churn", dimension:"Negara", model:"Random Forest", search:"", country:"Semua", index:0, message:""};
const root = document.getElementById("app");
function bucket(n, limits, names) {
  const i = limits.findIndex(x => Number(n) <= x);
  return names[i < 0 ? names.length - 1 : i];
}
function esc(s) {
  return String(s ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
}
function num(n) { return Number(n).toLocaleString("id-ID"); }
function pct(n) { return (Number(n) * 100).toFixed(1) + "%"; }
function parseCSV(text) {
  text = text.replace(/^\uFEFF/,"");
  const result = []; let row = [], cell = "", quoted = false;
  for(let i=0;i<text.length;i++) {
    const c=text[i];
    if(c === '"') {
      if(quoted && text[i+1] === '"') {cell+='"'; i++;}
      else quoted=!quoted;
    } else if(c === "," && !quoted) {row.push(cell);cell="";}
    else if((c === "\n" || c === "\r") && !quoted) {
      if(c === "\r" && text[i+1] === "\n") i++;
      row.push(cell); if(row.some(v=>v!=="")) result.push(row); row=[];cell="";
    } else cell+=c;
  }
  if(quoted) throw Error("Format tanda kutip CSV tidak lengkap.");
  row.push(cell); if(row.some(v=>v!=="")) result.push(row);
  const header=result.shift();
  if(!header || columns.slice(0,12).some(c=>!header.includes(c))) throw Error("Kolom CSV wajib belum lengkap.");
  const data=result.map(a=>Object.fromEntries(header.map((c,i)=>[c,a[i]??""])));
  if(!data.length || data.some(r=>!["0","1"].includes(r.churn))) throw Error("Data kosong atau nilai churn tidak valid.");
  if(new Set(data.map(r=>r.customer_id)).size !== data.length) throw Error("ID nasabah harus unik.");
  return data;
}
function card(label, value) {
  return '<div class="card"><span>'+esc(label)+'</span><strong>'+esc(value)+'</strong></div>';
}
function cards() {
  const churn=rows.reduce((a,r)=>a+Number(r.churn),0);
  const active=rows.reduce((a,r)=>a+Number(r.active_member),0);
  const n=rows.length;
  return '<h2>Ringkasan Nasabah</h2><div class="cards">'+[
    ["Total Nasabah",num(n)],["Nasabah Churn",num(churn)],["Nasabah Bertahan",num(n-churn)],
    ["Tingkat Churn",pct(n?churn/n:0)],["Tingkat Retensi",pct(n?1-churn/n:0)],["Nasabah Aktif",pct(n?active/n:0)]
  ].map(v=>card(v[0],v[1])).join("")+'</div>';
}
function selectOptions(values, chosen) {
  return values.map(v=>'<option value="'+esc(v)+'"'+(String(v)===String(chosen)?' selected':'')+'>'+esc(v)+'</option>').join("");
}
function groups() {
  const map = new Map(), fn=dimensions[state.dimension];
  rows.forEach(r=>{
    const k=String(fn(r)), v=map.get(k)||{label:k,total:0,churn:0};
    v.total++; v.churn+=Number(r.churn); map.set(k,v);
  });
  return [...map.values()].sort((a,b)=>a.label.localeCompare(b.label,undefined,{numeric:true})).slice(0,20);
}
function chart(data, rate) {
  const w=550,h=285,left=44,top=18,bottom=58,plotH=h-top-bottom,plotW=w-left-12;
  const max=rate?Math.max(10,Math.ceil(Math.max(...data.map(d=>d.churn/d.total*100))/10)*10):
    Math.max(1,...data.map(d=>d.total));
  const step=plotW/Math.max(data.length,1), y=v=>top+plotH-v/max*plotH;
  let svg='<svg class="chart" viewBox="0 0 '+w+' '+h+'" role="img" aria-label="Grafik churn">';
  for(let i=0;i<=4;i++) {
    const v=max*i/4, yy=y(v);
    svg+='<line x1="'+left+'" x2="'+(w-12)+'" y1="'+yy+'" y2="'+yy+'" stroke="#dce4ec"/>'+
      '<text x="'+(left-6)+'" y="'+(yy+4)+'" text-anchor="end" fill="#657589" font-size="11">'+
      (rate?v.toFixed(0)+"%":Math.round(v).toLocaleString("id-ID"))+'</text>';
  }
  data.forEach((d,i)=>{
    const x=left+i*step+step/2, bw=Math.min(rate?38:22,step*(rate?.65:.35));
    const bar=(v,xx,c)=>'<rect x="'+xx+'" y="'+y(v)+'" width="'+bw+'" height="'+Math.max(0,top+plotH-y(v))+'" rx="2" fill="'+c+'"/>';
    if(rate) {
      const v=d.churn/d.total*100; svg+=bar(v,x-bw/2,"#3978a8");
    } else {
      svg+=bar(d.total-d.churn,x-bw-1,"#25836b")+bar(d.churn,x+1,"#d65b57");
    }
    const label=d.label.length>13?d.label.slice(0,12)+"…":d.label;
    svg+='<text x="'+x+'" y="'+(h-bottom+18)+'" text-anchor="middle" fill="#52667a" font-size="'+(data.length>8?8:11)+'">'+esc(label)+'</text>';
  });
  if(rate && rows.length) {
    const avg=rows.reduce((a,r)=>a+Number(r.churn),0)/rows.length*100;
    svg+='<line x1="'+left+'" x2="'+(w-12)+'" y1="'+y(avg)+'" y2="'+y(avg)+'" stroke="#d65b57" stroke-width="2" stroke-dasharray="5 4"/>';
  }
  return svg+'</svg>';
}
function analysis() {
  const g=groups();
  return '<div class="toolbar"><h2>Eksplorasi Data dan Visualisasi Churn</h2><label>Dimensi '+
    '<select id="dimension">'+selectOptions(Object.keys(dimensions),state.dimension)+'</select></label></div>'+
    '<div class="grid"><section class="panel"><h3>Jumlah nasabah menurut '+esc(state.dimension)+'</h3>'+
    '<div class="legend"><span><i class="dot" style="background:#25836b"></i>Bertahan</span><span><i class="dot" style="background:#d65b57"></i>Churn</span></div>'+
    chart(g,false)+'</section><section class="panel"><h3>Tingkat churn menurut '+esc(state.dimension)+'</h3>'+
    '<div class="legend"><span><i class="dot" style="background:#d65b57"></i>Rata-rata keseluruhan</span></div>'+
    chart(g,true)+'</section></div>'+
    '<details class="panel" style="margin-top:12px"><summary>Tabel ringkasan</summary><div class="table-wrap"><table><thead><tr><th>Kelompok</th><th>Jumlah</th><th>Churn</th><th>Bertahan</th><th>Tingkat churn</th></tr></thead><tbody>'+
    g.map(d=>'<tr><td>'+esc(d.label)+'</td><td>'+num(d.total)+'</td><td>'+num(d.churn)+'</td><td>'+num(d.total-d.churn)+'</td><td>'+pct(d.churn/d.total)+'</td></tr>').join("")+
    '</tbody></table></div></details>';
}
function metrics() {
  const available=web.metrics||[];
  return '<h2>Pemodelan dan Klasifikasi</h2>'+
    '<p class="muted">Evaluasi model menggunakan 25% data uji.</p>'+
    '<div class="grid" style="margin-top:12px"><section class="panel"><div class="table-wrap"><table><thead><tr><th>Model</th><th>Akurasi</th><th>Presisi</th><th>Recall</th><th>F1</th></tr></thead><tbody>'+
    available.map(m=>'<tr><td>'+esc(m.model)+'</td>'+["akurasi","presisi","sensitivitas","f1"].map(k=>'<td>'+Number(m[k]).toFixed(3)+'</td>').join("")+'</tr>').join("")+
    '</tbody></table></div></section><section class="panel"><label>Algoritma klasifikasi <select id="model">'+
    selectOptions(available.map(m=>m.model),state.model)+'</select></label>'+distribution()+'</section></div>';
}
function distribution() {
  if(rows!==original) return '<p class="notice">Hasil model tersedia untuk dataset bawaan.</p>';
  const pred=web.distribution.filter(r=>r.model===state.model);
  const n=pred.reduce((a,r)=>a+r.jumlah,0), churn=pred.filter(r=>r.prediksi===1).reduce((a,r)=>a+r.jumlah,0);
  const p=n?churn/n*100:0;
  return '<p class="muted">Distribusi prediksi</p><div style="display:flex;align-items:center;gap:18px;margin-top:10px">'+
    '<div style="width:78px;height:78px;border-radius:50%;background:conic-gradient(#d65b57 0 '+p+'%,#25836b '+p+'% 100%);display:grid;place-items:center"><div style="width:48px;height:48px;border-radius:50%;background:white"></div></div>'+
    '<div class="legend"><span><i class="dot" style="background:#25836b"></i>Bertahan '+num(n-churn)+'</span><span><i class="dot" style="background:#d65b57"></i>Churn '+num(churn)+'</span></div></div>';
}
function classified() {
  return rows.slice().sort((a,b)=>Number(a.customer_id)-Number(b.customer_id));
}
function filtered() {
  let a=classified().filter(r=>(state.country==="Semua"||r.country===state.country) &&
    String(r.customer_id).includes(state.search.trim()));
  return a;
}
function value(r,k) {
  if(k==="churn") return Number(r[k])?"Churn":"Bertahan";
  if(k==="credit_card") return Number(r[k])?"Punya":"Tidak punya";
  if(k==="active_member") return Number(r[k])?"Aktif":"Tidak aktif";
  return r[k];
}
function results(title="Klasifikasi Setiap Nasabah") {
  const all=filtered(), size=25, max=Math.max(1,Math.ceil(all.length/size));
  state.index=Math.min(state.index,max-1);
  const list=all.slice(state.index*size,(state.index+1)*size);
  const countries=["Semua",...new Set(rows.map(r=>r.country))].sort((a,b)=>a==="Semua"?-1:b==="Semua"?1:a.localeCompare(b));
  return '<div class="toolbar"><h2>'+esc(title)+'</h2><button class="primary" id="download">Unduh CSV</button></div>'+
    '<div class="controls"><label>Cari ID <input type="text" id="search" value="'+esc(state.search)+'"></label>'+
    '<label>Negara <select id="country">'+selectOptions(countries,state.country)+'</select></label>'+
    '</div><p class="muted">'+num(all.length)+' nasabah</p><div class="table-wrap"><table><thead><tr>'+
    labels.map(l=>'<th>'+esc(l)+'</th>').join("")+'</tr></thead><tbody>'+
    list.map(r=>'<tr>'+columns.map(k=>'<td>'+esc(value(r,k))+'</td>').join("")+'</tr>').join("")+
    '</tbody></table></div><div class="pager"><button id="prev" '+(state.index===0?"disabled":"")+'>Sebelumnya</button>'+
    '<span>'+(state.index+1)+' / '+max+'</span><button id="next" '+(state.index>=max-1?"disabled":"")+'>Berikutnya</button></div>';
}
function download() {
  const quote=v=>'"'+String(v??"").replace(/"/g,'""')+'"';
  const csv=[labels.map(quote).join(","),...filtered().map(r=>columns.map(k=>quote(value(r,k))).join(","))].join("\r\n");
  const url=URL.createObjectURL(new Blob(["\ufeff"+csv],{type:"text/csv;charset=utf-8"}));
  const a=document.createElement("a"); a.href=url;a.download="hasil_churn.csv";a.click();URL.revokeObjectURL(url);
}
function admin() {
  if(state.page==="Dashboard Admin") return '<h2>Status Sistem</h2><div class="cards">'+
    card("Nasabah",num(rows.length))+card("Model",rows===original?"3":"0")+card("Mode","Demo")+'</div>'+
    '<p class="notice">Perubahan dataset hanya berlaku di tab browser ini.</p>';
  if(state.page==="Kelola Dataset") return '<h2>Dataset Aktif</h2><section class="panel">'+
    '<label>Impor CSV lokal <input type="file" id="upload" accept=".csv,text/csv"></label> '+
    '<button class="primary" id="reset">Kembalikan dataset awal</button><p class="muted">Impor lokal tidak mengubah data pengguna lain.</p></section>'+
    '<div class="table-wrap" style="margin-top:12px"><table><thead><tr>'+columns.slice(0,12).map(c=>'<th>'+esc(c)+'</th>').join("")+
    '</tr></thead><tbody>'+rows.slice(0,20).map(r=>'<tr>'+columns.slice(0,12).map(k=>'<td>'+esc(r[k])+'</td>').join("")+'</tr>').join("")+
    '</tbody></table></div>';
  if(state.page==="Kelola Model") return rows===original?metrics():'<p class="notice">Dataset baru memerlukan pelatihan pada aplikasi Python dalam ZIP.</p>';
  return '<h2>Peran Aplikasi</h2><section class="panel"><p>Management memantau analisis, CRM melihat prioritas nasabah, dan Admin mengelola data.</p>'+
    '<p class="muted">Pengelolaan akun tersedia pada aplikasi Python lengkap.</p></section>';
}
function content() {
  if(state.role==="Admin") return admin();
  if(state.page==="Dashboard Churn") return cards()+analysis()+(rows===original?metrics():"");
  if(state.page==="Dashboard CRM") return cards()+(rows===original?metrics():"");
  if(["Analisis Nasabah","Analisis Segmen"].includes(state.page)) return analysis();
  if(state.page==="Risiko Churn") return (rows===original?metrics():"")+'<p class="notice">Prediksi per nasabah tersedia pada aplikasi Python lengkap.</p>';
  if(state.page==="Prediksi Churn"||state.page==="Laporan") return rows===original?metrics():'<p class="notice">Hasil model belum tersedia untuk dataset ini.</p>';
  return results(state.page==="Ekspor Data"?"Ekspor Data Nasabah":"Daftar Nasabah");
}
function render() {
  root.innerHTML='<div class="shell"><aside><div class="brand">BI Customer Churn<small>BANK ANALYTICS</small></div>'+
    '<label class="side-label" for="role">Tampilan peran</label><select id="role">'+selectOptions(Object.keys(menus),state.role)+'</select>'+
    '<nav>'+menus[state.role].map(p=>'<button data-page="'+esc(p)+'" class="'+(p===state.page?"active":"")+'">'+esc(p)+'</button>').join("")+'</nav>'+
    '<p class="side-note">Demo GitHub Pages. Data dan model bawaan berasal dari project Python.</p></aside><main>'+
    '<h1>'+esc(state.page)+'</h1><p class="muted">BI Customer Churn Bank · '+num(rows.length)+' nasabah</p>'+
    (state.message?'<p class="notice">'+esc(state.message)+'</p>':"")+content()+
    '</main></div>';
  bind();
}
function bind() {
  const on=(id,event,fn)=>{const e=document.getElementById(id);if(e)e.addEventListener(event,fn);};
  on("role","change",e=>{state.role=e.target.value;state.page=menus[state.role][0];state.index=0;state.message="";render();});
  root.querySelectorAll("[data-page]").forEach(b=>b.onclick=()=>{state.page=b.dataset.page;state.index=0;state.search="";state.country="Semua";state.message="";render();});
  on("dimension","change",e=>{state.dimension=e.target.value;render();});
  on("model","change",e=>{state.model=e.target.value;state.index=0;render();});
  on("country","change",e=>{state.country=e.target.value;state.index=0;render();});
  on("search","change",e=>{state.search=e.target.value;state.index=0;render();});
  on("prev","click",()=>{state.index--;render();});
  on("next","click",()=>{state.index++;render();});
  on("download","click",download);
  on("reset","click",()=>{rows=original;state.message="Dataset awal dipulihkan.";render();});
  on("upload","change",async e=>{
    if(!e.target.files[0])return;
    try {rows=parseCSV(await e.target.files[0].text());state.message="Dataset lokal dimuat. Hasil model bawaan tidak diterapkan pada data baru.";}
    catch(err){state.message=err.message;}
    render();
  });
}
Promise.all([fetch("dataset_penjualan.csv").then(r=>{if(!r.ok)throw Error("CSV tidak tersedia");return r.text();}),
             fetch("web_data.json").then(r=>{if(!r.ok)throw Error("Hasil model tidak tersedia");return r.json();})])
  .then(([csv,model])=>{original=parseCSV(csv);rows=original;web=model;render();})
  .catch(e=>{root.textContent="Dashboard gagal dimuat: "+e.message;});
