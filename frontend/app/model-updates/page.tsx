import PublicNav from '../../components/PublicNav';
export const metadata={title:'Release notes'};
export const revalidate=60;
type Release={version:string,model_type:string,evaluated_at:string,raw_count:number,train_count:number,test_count:number};
export default async function Updates(){
  const response=await fetch((process.env.RELEASE_SERVICE_URL||'http://127.0.0.1:4001')+'/releases',{next:{revalidate:60},signal:AbortSignal.timeout(7000)});
  if(!response.ok) throw Error('Release feed unavailable');
  const rows:Release[]=await response.json();
  return <><PublicNav active="Release notes"/><main className="editorial"><div className="eyebrow"><span className="line"/> Model journal</div><h1>Release <em>notes.</em></h1><p className="lead">Published training runs and their evaluation populations.</p>{rows.length===0?<p>No model releases yet.</p>:rows.map(r=><article className="release" key={r.version}><small>{new Date(r.evaluated_at).toISOString().slice(0,10)} · {r.version}</small><h2>{r.model_type}</h2><p>{r.raw_count.toLocaleString('en-US')} source records · {r.train_count.toLocaleString('en-US')} training vehicles · {r.test_count.toLocaleString('en-US')} held-out examples</p></article>)}</main></>
}
