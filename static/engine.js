export const N=10, dirs=[[0,-1],[1,0],[0,1],[-1,0]];
export const maps={warehouse:{start:[1,8],goal:[8,1],walls:[[3,1],[3,2],[3,3],[3,4],[3,6],[3,7],[5,3],[6,3],[7,3],[7,4],[7,5],[5,7],[6,7]]},maze:{start:[0,9],goal:[9,0],walls:[[2,0],[2,1],[2,2],[2,3],[2,4],[2,6],[2,7],[2,8],[5,1],[5,2],[5,3],[5,4],[5,5],[5,6],[7,3],[7,4],[7,5],[7,6],[7,7]]},open:{start:[1,8],goal:[8,1],walls:[]}};
export const key=(x,z)=>`${x},${z}`;
export function blocked(x,z,walls){return x<0||z<0||x>=N||z>=N||walls.has(key(x,z));}
export function sense(robot,walls,offset=0){let [dx,dz]=dirs[(robot.dir+offset+4)%4],n=1;while(!blocked(robot.x+dx*n,robot.z+dz*n,walls))n++;return n*10-5;}
export function searchGrid(start,goal,walls,algorithm='astar',size=10){
 const names=['astar','dijkstra','bfs','dfs'];if(!names.includes(algorithm))throw Error('Unknown algorithm');
 const k=p=>p.join(','),inside=p=>p.length===2&&p.every(v=>Number.isInteger(v)&&v>=0&&v<size)&&!walls.has(k(p));
 if(!inside(start)||!inside(goal))return {found:false,path:[],visited:[],explored:0};
 const s=k(start),g=k(goal),queue=[{p:start,cost:0,priority:0}],cost=new Map([[s,0]]),prev=new Map(),seen=new Set(),visited=[];
 const directions=[[0,-1],[1,0],[0,1],[-1,0]];
 while(queue.length){
  if(algorithm==='astar'||algorithm==='dijkstra')queue.sort((a,b)=>a.priority-b.priority||b.cost-a.cost);
  const cur=algorithm==='dfs'?queue.pop():queue.shift(),id=k(cur.p);
  if(seen.has(id))continue;seen.add(id);visited.push(cur.p);
  if(id===g){const path=[];for(let x=g;x!==s;x=prev.get(x))path.unshift(x.split(',').map(Number));return {found:true,path,visited,explored:visited.length};}
  for(const [dx,dz] of (algorithm==='dfs'?[...directions].reverse():directions)){
   const p=[cur.p[0]+dx,cur.p[1]+dz],nk=k(p),ng=cur.cost+1;
   if(!inside(p)||seen.has(nk))continue;
   if((algorithm==='bfs'||algorithm==='dfs')?cost.has(nk):ng>=(cost.get(nk)??Infinity))continue;
   cost.set(nk,ng);prev.set(nk,id);queue.push({p,cost:ng,priority:ng+(algorithm==='astar'?Math.abs(p[0]-goal[0])+Math.abs(p[1]-goal[1]):0)});
  }
 }
 return {found:false,path:[],visited,explored:visited.length};
}
export function validRoute(start,goal,walls,result,size=10){if(!result.found)return false;let p=start;for(const n of result.path){if(n.some(v=>v<0||v>=size)||walls.has(n.join(','))||Math.abs(p[0]-n[0])+Math.abs(p[1]-n[1])!==1)return false;p=n;}return p.join(',')===goal.join(',');}
export function plan(start,goal,walls,algorithm='astar'){return searchGrid(start,goal,walls,algorithm,N);}
export function parse(source){
 const lines=source.split('\n').map((s,i)=>({s:s.split('//')[0].trim().toLowerCase(),i:i+1})).filter(x=>x.s);let i=0;
 function block(depth=0){if(depth>12)throw Error('Nesting limit exceeded');const out=[];while(i<lines.length){let {s,i:n}=lines[i];if(s==='end'||s==='else')break;i++;if(['forward','left','right','wait'].includes(s))out.push({op:s});else if(/^repeat \d+$/.test(s)){const count=Number(s.split(' ')[1]);if(count<1||count>100)throw Error(`Line ${n}: repeat must be 1–100`);const body=block(depth+1);if(lines[i++]?.s!=='end')throw Error(`Line ${n}: missing end`);out.push({op:'repeat',count,body});}else {const m=s.match(/^if (front|left|right) (<=|>=|==|<|>) (\d+)$/);if(!m)throw Error(`Line ${n}: invalid command`);const yes=block(depth+1);let no=[];if(lines[i]?.s==='else'){i++;no=block(depth+1);}if(lines[i++]?.s!=='end')throw Error(`Line ${n}: missing end`);out.push({op:'if',sensor:m[1],cmp:m[2],value:+m[3],yes,no});}}return out;}
 const out=block();if(i!==lines.length)throw Error(`Line ${lines[i].i}: unexpected ${lines[i].s}`);return out;
}
export function compare(a,op,b){return ({'<':a<b,'>':a>b,'<=':a<=b,'>=':a>=b,'==':a===b})[op];}
export async function execute(ast,step,read,alive,limit=500){let count=0;async function walk(nodes){for(const n of nodes){if(!alive())return;if(++count>limit)throw Error('Execution limit reached');if(n.op==='repeat'){for(let j=0;j<n.count&&alive();j++)await walk(n.body);}else if(n.op==='if')await walk(compare(read(n.sensor),n.cmp,n.value)?n.yes:n.no);else await step(n.op);}}await walk(ast);}
export function circuit(mode,{power=true,resistance=220,button=false,distance=40,time=0}={}){const r=Number(resistance);const active=power&&(mode==='blink'?Math.floor(time/500)%2===0:mode==='button'?button:distance<20);const current=active?(5-2)/Math.max(1,r)*1000:0;return {active,current,warning:current>20,voltage:active?2:0};}
