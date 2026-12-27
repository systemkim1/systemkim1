const root='https://github.com/systemkim1/systemkim1',file=root+'/blob/main/',run=root+'/actions/runs/';
const main=document.querySelector('main'),name='systemkim1의 잡동사니';
const icons=[
'<path fill="#fffdf1" d="M6 14Q30 8 50 21Q70 8 94 14V70Q70 63 50 76Q27 63 6 70Z"/><path d="M50 21V76M17 27l21 4m-21 9 21 4m-21 9 12 2M62 31l20-4m-20 17 20-4"/><path fill="#ff946a" d="M71 13v40l8-8 8 6V12Z"/>',
'<rect fill="#fffdf1" x="7" y="9" width="86" height="64" rx="8"/><path d="M7 26h86M18 18h2m7 0h2m7 0h2"/><path stroke-width="5" d="M33 39 21 50l12 10m34-21 12 11-12 10m-13-23-8 26"/>',
'<path fill="#fffdf1" d="M50 4Q65 16 85 16V39Q84 62 50 77 16 62 15 39V16Q35 16 50 4Z"/><path fill="#9682ed" d="M36 36V27a14 14 0 0 1 28 0v9M29 36h42v22H29Z"/><path d="M50 44v6"/>'];
const rows=[
['개념서','정보보안기사 통합 개념서','필기 5과목부터 실기 모의고사까지. 18주 학습 순서에 맞춰 읽는 공개 편집판입니다.','study','01 / STUDY','#bce8d3',0],
['개발 노트','실패한 테스트가 0개인데 왜 빨간불일까?','pytest 종료 코드 5를 만난 날, 서버의 첫 화면을 확인하는 테스트를 만들었습니다.','pytest','02 / PYTHON','#ffe09d',1],
['운영 기록','초록색 체크 뒤에 숨은 권한 오류','GitHub Actions가 만든 잠금 파일이 저장소에 없었습니다. 생성과 저장을 나눠 확인한 과정입니다.','lock','03 / GITHUB','#cfc2ff',2],
['개념서','과목별 개념신문 5편','시스템, 네트워크, 애플리케이션, 정보보안 일반, 관리와 법규를 짧게 복습합니다.','papers','04 / REVIEW','#ffcfbd',0],
['개발 노트','Conda에서만 설치가 멈춘 이유','Python 2.9를 요청하던 작업을 찾아 환경 설정을 한곳으로 모았습니다.','conda','05 / CONDA','#bddffa',1],
['운영 기록','보안 보고서의 0건을 읽는 법','검사 범위, 실행 로그, 보고서의 커밋을 대조하는 방법을 정리했습니다.','audit','06 / SECURITY','#bce8d3',2],
['개념서','필기 개념을 실기 답안으로','75개 항목과 8개 사례를 담은 보강편입니다. 예시 답안을 열기 전에 먼저 써 보세요.','practice','07 / PRACTICE','#cfc2ff',0],
['개발 노트','대시보드에 숫자가 표시되기까지','보안 도구의 결과를 모으고 비교해 Python 서버에서 보여 주는 과정을 따라갑니다.','server','08 / PROJECT','#ffe09d',1],
['운영 기록','백업이 끝나면 무엇을 확인할까?','작업 완료 로그부터 복원 연습까지, 백업 점검에 필요한 질문을 정리했습니다.','backup','09 / BACKUP','#ffcfbd',2]];
const weeks=['운영체제와 접근권한','시스템 위협과 클라우드','계층·주소·서브넷·장비','프로토콜 보호와 네트워크 방어','인터넷 서비스와 전자상거래','웹·REST API와 개발 보안','인증·접근통제·전자서명','암호·해시와 키 관리','관리체계와 위험관리','개인정보 보호와 안전조치','정보통신망과 기반시설 관련 법률','운영체제와 서비스 보안 설정','로그·침해 대응·백업 복구','자산 분석과 이행계획','최신 보안 기술','객관식 100문항과 해설','권한과 서브넷 계산','위험·탐지·복구 계산'];
const pages=[5,16,31,45,61,76,89,99,110,122,138,149,166,177,184,196,216,241,261];
const papers=[['시스템 보안','권한을 바꿨다면 어느 로그에서 변경 사실을 확인할 수 있을까요?',5],['네트워크 보안','주소와 경로, 통신 허용 정책을 구분해 봅니다.',6],['어플리케이션 보안','인터넷 서비스와 전자상거래에서 입력과 권한을 점검합니다.',6],['정보보안 일반','인증과 인가, 암호화와 무결성 검증의 역할을 비교합니다.',6],['정보보안 관리 및 법규','조직의 위험을 평가하고 필요한 관리 절차를 정리합니다.',9]];
const posts={
pytest:['단서는 마지막 줄 바로 위에 있었다','로그의 마지막 줄에는 <code>exit code 5</code>가 찍혔다. 위로 조금 올려 보니 <code>collected 0 items</code>가 보였다. pytest가 실행할 테스트 자체를 찾지 못했다.','무엇을 확인할까?','사용자 입장에서 가장 먼저 필요한 건 서버가 응답하고 첫 화면이 열리는 것이다. 공용 테스트에서 임시 폴더를 보고서 경로로 지정하고 서버는 내 컴퓨터 안에서만 접근 가능한 임시 포트로 띄웠다.','<code>/api/health</code>의 JSON에서 상태가 ok인지 확인하고, 첫 화면의 HTTP 상태가 200이며 본문에 HTML이 있는지도 확인한다. 중간에 검사가 실패해도 서버는 종료한다.','실행 결과를 읽는 기준','Python과 Conda가 같은 테스트 파일을 실행한다. 이제 초록색 체크 옆에서 실제로 실행된 테스트 수를 확인한다. 이 한 건으로 화면의 모든 기능을 검증한 것은 아니다.',[['처음 실패한 로그',run+'51715925404'],['테스트 코드',file+'tests/test_dashboard.py'],['수정 후 실행',run+'52084944912']]],
conda:['테스트에 도달하기 전에 멈췄다','같은 저장소에서 Python 작업은 끝났는데 Conda 작업만 실패했다. 실패한 단계는 패키지 설치보다 앞선 인터프리터 설정이었다. 로그에는 <code>Version 2.9 with arch x64 not found</code>라고 적혀 있었다.','버전은 어디에서 정할까?','기존 워크플로는 Python 2.9를 직접 요청했다. 반면 <code>environment.yml</code>에는 3.12가 들어 있었다. 앞단의 잘못된 버전 지정을 없애고 환경 파일에서 버전을 읽도록 바꿨다.','테스트 전에는 활성화된 환경의 이름을 대조하고 <code>python -m pip check</code>로 의존성 충돌을 확인한다.','같은 테스트로 비교하기','개별 환경에서 같은 대시보드 테스트를 실행한다. 한쪽에서만 문제가 생기면 인터프리터 버전과 설치된 패키지부터 비교할 수 있다.',[['환경 파일',file+'environment.yml'],['Conda 워크플로',file+'.github/workflows/python-package-conda.yml'],['실행 기록',run+'52084944973']]],
lock:['생성에 성공하고 저장에 실패했다','자동화의 마지막 단계에서 예상한 파일이 보이지 않았다. 실행 로그에는 잠금 파일을 만들었다는 문장과 GitHub가 푸시를 거절했다는 문장이 함께 있었다.','권한이 달라지는 경계','일반 파일을 저장하는 작업과 워크플로 폴더에 쓰는 작업에는 서로 다른 권한이 적용된다. 기존 스크립트는 두 번째 푸시가 실패해도 안내 문구만 남기고 끝났다.','먼저 생성 도구가 기존 커밋 참조를 변경하지 않는지 검사한다. 검증한 사본을 일반 폴더에 저장한 뒤 같은 커밋에서 원본과 사본을 비교한다.','쓰기가 필요 없는 경우','파일이 같으면 작업은 여기서 끝난다. 서로 다르면 전용 쓰기 권한이 있는 경우에만 원본 하나를 갱신한다. 권한이 없으면 경고를 남기므로 사본만 바뀐 상태를 알아볼 수 있다.',[['잠금 원본',file+'.github/workflows/actions.lock'],['자동 저장 사본',file+'lockfiles/actions.lock'],['비교 실행 기록',run+'52084944884']]],
audit:['보고서의 숫자보다 앞서 볼 것','점검 도구가 끝까지 실행됐을 때와 검사 결과 파일이 비어 있을 때 모두 0이라는 숫자가 보일 수 있다. 그래서 먼저 보고서의 대상 커밋과 실행 시점을 확인한다.','두 줄의 로그를 비교하기','예를 들어 2026년 12월 27일 기록에서 Semgrep은 22개 파일에 347개 규칙을 적용했다. 결과는 0건이었다. 이 숫자는 해당 커밋과 검사 범위에 한정된다.','비밀정보 검사와 코드 패턴 검사는 서로 다른 질문에 답한다. 한 도구의 결과로 다른 검사를 대신하지 않는다.','다음 점검에서','검사 대상 파일 수가 갑자기 줄었다면 제외 경로나 빌드 오류부터 확인한다. 도구와 규칙이 바뀐 경우에도 이전 수치와 단순 비교하지 않는다.',[['예시 실행',run+'52084944884'],['최신 보고서',file+'security-reports/summary/SECURITY_REPORT.md'],['기록 보관함',file+'security-reports/INDEX.md']]],
server:['서로 다른 도구의 결과를 한 화면에','보안 도구마다 파일 이름과 심각도 표기 방식이 다르다. 집계 스크립트는 결과를 읽어 도구 이름, 대상, 규칙, 심각도처럼 비교 가능한 항목으로 정리한다.','새로 발견된 것과 사라진 것','직전 결과와 이번 결과를 비교한다. 같은 경고라도 코드가 이동하면 위치가 달라질 수 있다. 해결 건수만 확인하지 말고 새 경고의 규칙과 파일도 함께 살펴본다.','서버는 요약 파일을 읽어서 첫 화면과 JSON API로 제공한다.','정적 블로그에서 볼 수 있는 것','이 블로그는 GitHub Pages에서 정적 파일로 제공된다. Python 서버는 별도 프로그램이다. 아래 링크에서 서버 코드와 저장된 결과를 볼 수 있다.',[['집계',file+'scripts/aggregate_security_reports.py'],['비교',file+'scripts/compare_snapshots.py'],['서버',file+'app/server.py']]],
backup:['백업 작업이 남기는 두 가지 질문','어떤 데이터가 언제 복사됐는가? 그 복사본으로 필요한 서비스를 다시 열 수 있는가? 작업 완료 화면만으로는 두 번째 질문에 답하기 어렵다.','운영 기록에 남길 항목','대상과 정책 이름, 예정 시각과 실제 종료 시각, 처리한 데이터 양, 제외된 항목을 확인한다. 앞선 실행보다 용량이 크게 줄었다면 대상 경로나 제외 설정을 살펴본다.','실패 후 재수행했다면 최초 실패 원인과 재수행 결과를 나란히 남긴다. 같은 오류가 반복될 때 유용한 단서가 된다.','복원 연습 체크리스트','격리된 연습 환경에서 복사본을 열 수 있는지, 파일 내용과 권한이 맞는지, 복구에 얼마나 걸리는지를 확인한다. 실제 운영 데이터를 덮어쓰지 않도록 대상 경로를 먼저 구분한다.',[['13주차 복습','books/master.pdf#page=166'],['실기 보강편','#practice']]]};
function link(label,url,primary=false){return '<a class="btn '+(primary?'primary':'')+'" href="'+url+'">'+label+' '+(url[0]==='#'?'→':'↗')+'</a>'}
function row(i,title,desc,url,tag){return '<a class="row" href="'+url+'"><span class="mono">'+i+'</span><div style="flex:1"><h3>'+title+'</h3><p>'+desc+'</p></div><em>'+tag+' ↗</em></a>'}
const note='<p class="sub">ChatGPT를 활용해 편집한 개인 학습 자료입니다. 공식 교재나 기출문제가 아닙니다. 출제 범위는 <a href="https://www.cq.or.kr/">KCA 자격검정</a>, 법령은 <a href="https://www.law.go.kr/">국가법령정보센터</a>에서 시험일 기준으로 확인하세요.</p>';
function intro(tag,title,desc){return '<div class="intro"><small>'+tag+'</small><h1>'+title+'</h1><p>'+desc+'</p></div>'}
function library(dev){
main.innerHTML=(dev?intro('FIELD NOTES','개발과 운영 노트','오류 메시지부터 수정 후 확인한 기록까지, 직접 따라갈 수 있도록 코드와 로그를 함께 남깁니다.'):
'<section class="hero"><div><small>SYSTEMKIM1 / TECH BLOG</small><h1>systemkim1의 잡동사니</h1><p>서버를 돌보고 코드를 고치며 배운 것들.<br>정보보안기사 공부부터 자동화 실험까지 기록합니다.</p><div class="linkset">'+link('개념서 읽기','#study',true)+link('개발 노트','#dev')+'</div></div><img src="desk.svg" alt="책과 커피 옆에 놓인 웃는 레트로 컴퓨터"></section>')+
'<div class="head"><h2>글과 자료 <span class="count" id="num"></span></h2><input type="search" aria-label="글과 자료 검색" placeholder="제목과 내용 검색" id="query"></div><div class="filters"></div><div class="grid" id="cards"></div>';
let category='전체';const input=main.querySelector('input'),cats=dev?['전체','개발 노트','운영 기록']:['전체','개념서','개발 노트','운영 기록'];
function refresh(){
const cards=rows.filter(r=>(!dev||r[0]!=='개념서')&&(category==='전체'||r[0]===category)&&[...r,...(posts[r[3]]||[]),...(r[3]==='study'?weeks:r[3]==='papers'?papers:[])].join(' ').toLowerCase().includes(input.value.trim().toLowerCase()));
main.querySelector('#num').textContent=cards.length+'건';
main.querySelector('#cards').innerHTML=cards.map(([cat,title,desc,id,tag,color,icon])=>'<a class="card" href="#'+id+'"><div class="art" style="--tone:'+color+'"><span class="mono">'+tag+'</span><svg viewBox="0 0 100 80" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="3.3" stroke-linejoin="round" stroke-linecap="round">'+icons[icon]+'</svg></div><div class="cardbody"><h3>'+title+'</h3><p>'+desc+'</p><b>'+cat+' 읽기 →</b></div></a>').join('')||'<p>검색 결과가 없습니다. 다른 단어를 입력해 보세요.</p>';
main.querySelectorAll('button').forEach(b=>{b.classList.toggle('on',b.textContent===category);b.setAttribute('aria-pressed',b.textContent===category)})}
for(const cat of cats){let b=document.createElement('button');b.textContent=cat;b.onclick=()=>{category=cat;refresh()};main.querySelector('.filters').append(b)}
input.oninput=refresh;refresh()}
function render(){
const id=location.hash.slice(1)||'home',r=rows.find(i=>i[3]===id);
const group=['study','papers','practice'].includes(id)?'study':Object.hasOwn(posts,id)?'dev':id;
document.querySelectorAll('nav a').forEach(a=>a.classList.toggle('active',a.hash==='#'+group));
document.title=(r?r[1]+' · ':id==='dev'?'개발 노트 · ':id==='about'?'소개 · ':'')+name;
if(id==='study'){
main.innerHTML=intro('STUDY / 2027–2029','정보보안기사 개념서','필기 5과목과 실기를 연결하는 18주 학습 과정입니다. 주차를 선택하면 통합 개념서의 해당 쪽이 열립니다.')+
'<div class="linkset">'+link('통합 개념서 · PDF 422쪽','books/master.pdf',true)+link('개념신문 5편','#papers')+link('실기 보강편','#practice')+'</div><p class="sub">2026.12.14 정밀 통합 개정판 기반 · 원본 433쪽에서 공식 출제기준 원문 272~282쪽을 제외했습니다. 인쇄 쪽수 283쪽부터는 PDF 위치가 11쪽 앞섭니다.</p><div class="head"><h2>18주 학습 목차</h2></div>'+
weeks.map((t,i)=>row(String(i+1).padStart(2,'0')+'주',t,'', 'books/master.pdf#page='+pages[i],pages[i]+'–'+(pages[i+1]-1)+'쪽')).join('')+
'<div class="head"><h2>심화와 모의고사</h2></div>'+[['실기 질문과 답안',275],['심화 36단원',309],['실기 모의고사 A형',398],['실기 모의고사 B형',407]].map(([t,n])=>row('PDF',t,'','books/master.pdf#page='+n,n+'쪽')).join('')+note
}else if(id==='papers'){
main.innerHTML=intro('STUDY / NEWSPAPER','과목별 개념신문','한 과목씩 골라 핵심 개념을 읽고 스스로 설명해 보세요.')+papers.map(([t,d,n],i)=>row('0'+(i+1),t,d,'books/paper0'+(i+1)+'.pdf',n+'쪽 PDF')).join('')+link('18주 학습 목차','#study')+note
}else if(id==='practice'){
main.innerHTML='<article>'+intro('PRACTICE / 33 PAGES','필기 개념을 실기 답안으로','실기 보강편에서 75개 항목과 8개 종합 사례를 살펴보세요. 아래 질문은 먼저 답을 적은 뒤 열어 보세요.')+'<div class="linkset">'+link('실기 보강편 PDF','books/practice.pdf',true)+link('개념서 목차','#study')+'</div><h2>스스로 설명하기</h2>'+[['로그인에 성공한 사용자가 다른 사람의 문서를 볼 수 있다면?','인증은 사용자의 신원을 확인하고, 인가는 해당 문서를 볼 권한을 확인합니다. 서버에서 요청마다 문서 소유자와 접근 권한을 검사하고, 다른 계정으로 접근이 거절되는지 확인합니다.'],['백업 작업이 성공했을 때 추가로 확인할 것은?','백업 대상과 시점을 확인한 뒤 격리 환경에서 복원을 연습합니다. 파일의 무결성과 서비스가 정상화될 때까지 걸린 시간을 기록합니다.'],['보안 검사 결과가 0건이면 어떤 근거를 더 볼까요?','대상 커밋과 실제 검사한 파일 수, 적용 규칙과 제외 범위, 검사 도구의 종료 상태를 확인합니다.']].map(([q,a])=>'<details><summary>'+q+'</summary><p>'+a+'</p></details>').join('')+note+'</article>'
}else if(id==='about'){
main.innerHTML='<article>'+intro('ABOUT / SYSTEMKIM1','안녕하세요, systemkim1입니다.','서버 운영과 백업에 관심이 많고, 반복해서 확인하는 일은 Python과 GitHub Actions로 자동화하고 있습니다.')+'<h2>왜 잡동사니인가요?</h2><p>나중에 가장 쓸모 있었던 건 종종 한 줄의 오류 메시지였습니다. 설정을 바꾼 이유와 그 뒤에 확인한 결과를 함께 남겨 두면, 다음에 같은 문제를 만났을 때 어디에서 시작할지 알 수 있습니다.</p><h2>자료를 읽으실 때</h2><p>개발 노트에는 당시의 커밋과 실행 기록을 연결했습니다. 최신 상태는 저장소에서 확인해 주세요. 학습 자료는 ChatGPT로 만든 개념서와 개념신문을 공개용으로 다시 편집했습니다.</p>'+note+'<div class="linkset">'+link('GitHub 저장소',root,true)+link('자료 목록','#home')+'</div></article>'
}else if(Object.hasOwn(posts,id)){
const article=document.createElement('article');
function part(tag,txt,parent=article){
 const el=document.createElement(tag);el.textContent=txt;parent.append(el);return el
}
const back=part('a','← 개발과 운영 노트');back.href='#dev';back.className='back';
part('h1',r[1]);part('small',r[4]);
const post=posts[id];
['h2','p','h2','p','p','h2','aside'].forEach((tag,i)=>{
 const el=part(tag,'');
 post[i].split(/<\/?code>/).forEach((v,k)=>{if(k%2)part('code',v,el);else el.append(v)})
});
const groupLinks=part('div','');groupLinks.className='linkset';
for(const [label,dest] of post[7]){
 const url=new URL(dest,location.href);
 if(url.protocol!=='https:'&&url.origin!==location.origin)continue;
 const a=part('a',label+' ↗',groupLinks);a.className='btn';a.href=url.href
}
main.replaceChildren(article)
}else library(id==='dev');
window.scrollTo(0,0)
}
window.addEventListener('hashchange',render);render()
