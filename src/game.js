const db = window.SAHTEKAR_DATA;

const $=id=>document.getElementById(id), app=$('app');let wordLevel="random",hintLevel="random", names=[],count=1,cats=new Set(),round=null,index=0,shown=false,seen=false,votes=new Set();const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));

function screen(step,html){$('step').textContent=step;app.innerHTML=html;window.scrollTo(0,0)}

function btn(t,fn,cls='',disabled=false){return `<button class="${cls}" onclick="${fn}" ${disabled?'disabled':''}>${t}</button>`}

function pick(a){return a[Math.floor(Math.random()*a.length)]}

function home() {
  const totalWords = Object.values(db).reduce((sum, rows) => sum + rows.length, 0);
  const previewLabel = totalWords < 9000 ? ' (ön sürüm)' : '';
  screen('', '<div class="tag">Emir bize bir oyun hediye etti, biz gariban köpekler artık özgür. EMİR EN İYİ DOSTUMUZ, EMİR SENİ ÇOK SEVİYORUZ</div><h1>Aramızda bir<br>sahtekar var.</h1><p>Herkes kelimeyi biliyor. Bazıları hariç. İpuçlarını takip et, kimliğini gizle ve sahtekarları bul.</p><div class="panel">3–10 oyuncu<br><br>' + Object.keys(db).length + ' kategori · ' + totalWords + ' kelime' + previewLabel + '<br><br>Tek telefonla, çevrimdışı</div>' + btn('Oyuna başla', 'players()'));
}

function players(){screen('01 / 06','<h2>Kimler oynuyor?</h2><p>En az 3, en fazla 10 oyuncu ekle.</p><form id="nameform"><div class="row"><input id="name" maxlength="30" placeholder="Oyuncu adı" autocomplete="off"><button type="submit" '+(names.length>=10?'disabled':'')+'>Ekle</button></div></form><div id="err" class="error"></div>'+names.map((n,i)=>`<div class="row panel" style="padding:12px;margin:8px 0"><span style="flex:1">${i+1}. ${esc(n)}</span><button class="secondary" onclick="removeName(${i})" aria-label="Oyuncuyu sil">×</button></div>`).join('')+`<p class="small">${names.length}/10 oyuncu</p>`+btn('Tamamlandı','roles()','',names.length<3)+btn('Ana ekran','home()','secondary'));$('nameform').onsubmit=e=>{e.preventDefault();let n=$('name').value.trim();if(!n||names.length>=10)return;if(names.some(x=>x.toLocaleLowerCase('tr')===n.toLocaleLowerCase('tr'))){$('err').textContent='Bu isim zaten ekli.';return}names.push(n);players();if(names.length<10)$('name').focus()}}

function removeName(i){names.splice(i,1);players()}

function roles(){let max=Math.min(3,names.length-1);count=Math.min(count,max);screen('02 / 06','<h2>Kaç sahtekar?</h2><p>En fazla 3 sahtekar seçebilirsin. En az bir dürüst oyuncu kalmalı.</p><div class="grid">'+Array.from({length:max},(_,i)=>btn(i+1,`setCount(${i+1})`,count===i+1?'':'secondary')).join('')+'</div>'+btn('Devam et','categories()')+btn('Geri','players()','secondary'))}

function setCount(n){count=n;roles()}

function categories(){screen('03 / 06','<h2>Kategorileri seç</h2><p>En az bir kategori seç. Kelime, seçilen havuzdan rastgele çekilecek. Ön sürümde 3 sahtekar için yeterli ipucu bulunan kayıtlar kullanılır.</p>'+btn(cats.size===Object.keys(db).length?'Tüm seçimleri kaldır':'Tümünü seç','allCats()','secondary')+Object.keys(db).map((k,i)=>`<button class="choice ${cats.has(k)?'on':''}" onclick="toggleCat(${i})"><span>${esc(k)}<br><small>${db[k].length} kelime</small></span><span>${cats.has(k)?'✓':'○'}</span></button>`).join('')+btn(cats.size===Object.keys(db).length?'Tüm seçimleri kaldır':'Tümünü seç','allCats()','secondary')+btn('Devam et','difficulty()','',!cats.size)+btn('Geri','roles()','secondary'))}

function toggleCat(i){let k=Object.keys(db)[i];cats.has(k)?cats.delete(k):cats.add(k);categories()}

function allCats(){cats=cats.size===Object.keys(db).length?new Set():new Set(Object.keys(db));categories()}const labels={easy:'Kolay',medium:'Orta',hard:'Zor',random:'Rastgele'};
function difficulty(){const choices=(kind,current)=>Object.entries(labels).map(([k,v])=>btn(v,`setLevel('${kind}','${k}')`,current===k?'choice on':'choice')).join('');screen('04 / 06','<h2>Oyun zorluğu</h2><div class="panel"><b>Kelime zorluğu</b><p class="small">Dürüst oyuncuların asıl kelimesi</p>'+choices('word',wordLevel)+'</div><div class="panel"><b>İpucu zorluğu</b><p class="small">Her sahtekara farklı ipucu verilir</p>'+choices('hint',hintLevel)+'</div>'+btn('Rolleri dağıt','start()')+btn('Geri','categories()','secondary'))}
function setLevel(kind,value){if(!Object.hasOwn(labels,value))return;if(kind==='word')wordLevel=value;else hintLevel=value;difficulty()}
function shuffle(a){a=[...a];for(let i=a.length-1;i>0;i--){let j=Math.floor(Math.random()*(i+1));[a[i],a[j]]=[a[j],a[i]]}return a}

// Selection is kept separate from screen rendering for later unit tests.
function eligibleWords(selectedCategories, selectedDifficulty, impostorCount) {
  return selectedCategories.flatMap(category => db[category])
    .filter(item => selectedDifficulty === "random" || item.difficulty === selectedDifficulty)
    .filter(item => ["easy", "medium", "hard"].every(level => item.hints[level].length >= impostorCount));
}

function start() {
  if (!cats.size || names.length < 3) return;
  let pool = eligibleWords([...cats], wordLevel, count);
  if (!pool.length) {
    alert('Bu ayarlarda yeterli farklı ipucu yok.');
    return;
  }
  if (round && pool.length > 1) pool = pool.filter(item => item.word !== round.word);
  const item = pick(pool);
  const actualHintLevel = hintLevel === 'random' ? pick(['easy', 'medium', 'hard']) : hintLevel;
  const ids = names.map((_, i) => i);
  for (let i = ids.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [ids[i], ids[j]] = [ids[j], ids[i]];
  }
  const fakeIds = ids.slice(0, count);
  const chosen = shuffle(item.hints[actualHintLevel]).slice(0, count);
  round = {
    ...item,
    hintsByPlayer: Object.fromEntries(fakeIds.map((id, i) => [id, chosen[i]])),
    hintDifficulty: actualHintLevel,
    fakes: new Set(fakeIds)
  };
  index = 0;
  shown = false;
  seen = false;
  votes.clear();
  reveal();
}

function reveal(){let fake=round.fakes.has(index);screen('05 / 06',`<div class="center"><div class="tag">OYUNCU ${index+1} / ${names.length}</div><h1>${esc(names[index])}</h1><p>${shown?'Ekranı başkasına gösterme.':'Telefonu yalnızca bu oyuncu görmeli.'}</p></div><div class="panel center">${shown?`<div class="tag">${fake?'SAHTEKAR · İPUCUN':'DÜRÜST · KELİMEN'}</div><div class="word">${esc(fake?round.hintsByPlayer[index]:round.word)}</div>`:'<div class="word">••••••</div><p>Gizli bilgi</p>'}</div>`+btn(shown?'Kapat':'Kelimeyi göster',shown?'hideWord()':'showWord()')+btn(index===names.length-1?'Tamamlandı':'Sonraki oyuncu','nextPlayer()','secondary',shown||!seen))}

function showWord(){shown=true;seen=true;reveal()}

function hideWord(){shown=false;reveal()}

function nextPlayer(){if(shown||!seen)return;if(index===names.length-1){lobby();return}index++;seen=false;reveal()}

function lobby(){screen('06 / 06','<div class="center"><div class="tag">TARTIŞMA ZAMANI</div><h1>Oyun başladı!</h1><p>Herkes kelimesini gördü. Şimdi sırayla konuşun ve sahtekarları bulmaya çalışın.</p></div><div class="panel center">'+names.length+' oyuncu · '+count+' sahtekar<p>Süreyi ve konuşma kurallarını siz belirleyin.</p></div>'+btn('Oylamayı başlat','vote()'))}

function vote(){screen('06 / 06','<h2>Sahtekar kim?</h2><p>Ortak kararınızı girin. Tam olarak '+count+' oyuncu seçmelisiniz.</p>'+names.map((n,i)=>`<button class="choice ${votes.has(i)?'on':''}" onclick="toggleVote(${i})" ${!votes.has(i)&&votes.size===count?'disabled':''}>${esc(n)}<span>${votes.has(i)?'✓':'○'}</span></button>`).join('')+`<p class="small">${votes.size}/${count} seçim</p>`+btn('Sonuçları açıkla','results()','',votes.size!==count)+btn('Tartışmaya dön','lobby()','secondary'))}

function toggleVote(i){if(votes.has(i))votes.delete(i);else if(votes.size<count)votes.add(i);vote()}

function results(){if(votes.size!==count)return;let correct=[...votes].filter(i=>round.fakes.has(i)).length;screen('SONUÇ',`<div class="tag">TUR TAMAMLANDI</div><h1>${correct===count?'Sahtekarlar bulundu!':'Sahtekarlar gizlendi!'}</h1><p>${correct}/${count} sahtekar doğru tespit edildi.</p><div class="panel"><div class="small">OYUN KELİMESİ · ${esc(round.category)} · ${labels[round.difficulty]}</div><div class="word">${esc(round.word)}</div><div class="small">SAHTEKARLARIN İPUCU · ${labels[round.hintDifficulty]}</div></div><h2>Gerçek sahtekarlar</h2>${[...round.fakes].map(i=>`<div class="result">${esc(names[i])}<br><b>${esc(round.hintsByPlayer[i])}</b></div>`).join('')}<h2>Oylama sonucu</h2>${names.map((n,i)=>`<div class="result"><b>${esc(n)}</b><br><span class="small">${round.fakes.has(i)?'Sahtekar':'Dürüst'} · ${votes.has(i)?'Seçildi':'Seçilmedi'}</span></div>`).join('')}`+btn('Aynı ayarlarla yeni tur','start()')+btn('Zorluğu değiştir','difficulty()','secondary')+btn('Ayarları değiştir','players()','secondary')+btn('Yeni oyun','reset()','secondary'))}

function reset(){names=[];count=1;wordLevel=hintLevel="random";cats.clear();round=null;votes.clear();home()}home();
