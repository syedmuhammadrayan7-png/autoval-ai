'use client';
import {createContext,useContext,useEffect,useState} from 'react';
import {usePathname,useRouter} from 'next/navigation';
import Link from 'next/link';
import {LayoutDashboard,CarFront,History,ChartNoAxesCombined,Settings,ShieldCheck,PanelLeftClose,PanelLeftOpen,ChevronRight,LogOut,ScanLine} from 'lucide-react';
import Brand from './Brand';
import {api,forget,User} from '../lib/api';
import {useResource} from '../hooks/useResource';
import {Busy,Failure} from './States';
const Session=createContext<{user:User,refresh:()=>void}|null>(null);
export function useSession(){return useContext(Session)!}
const menu=[{path:'/dashboard',label:'Overview',icon:LayoutDashboard},{path:'/dashboard#valuation',label:'AI valuation',icon:ScanLine},{path:'/garage',label:'My garage',icon:CarFront},{path:'/history',label:'Prediction history',icon:History},{path:'/metrics',label:'Model performance',icon:ChartNoAxesCombined},{path:'/settings',label:'Settings',icon:Settings},{path:'/admin',label:'Administration',icon:ShieldCheck}];
export default function Workspace({children}:{children:React.ReactNode}){
  const {data:user,error,status,reload}=useResource<User>('/me'),path=usePathname(),router=useRouter(),[compact,setCompact]=useState(false),[logoutError,setLogoutError]=useState('');
  useEffect(()=>{if(status===401)router.replace('/login?next='+encodeURIComponent(path));else if(path==='/admin'&&user&&user.role!=='admin')router.replace('/dashboard')},[user,status,path,router]);
  useEffect(()=>{const expired=()=>router.replace('/login?next='+encodeURIComponent(path));window.addEventListener('autoval:expired',expired);return ()=>window.removeEventListener('autoval:expired',expired)},[path,router]);
  async function logout(){try{await api('/logout',{method:'POST'},false);forget();router.replace('/login')}catch(e){setLogoutError((e as Error).message)}}
  if(!user)return <div className="gate"><Brand/>{error&&status!==401?<Failure message={error} retry={reload}/>:<Busy text="Opening your workspace…"/>}</div>;
  if(path==='/admin'&&user.role!=='admin')return <Busy/>;
  return <Session.Provider value={{user,refresh:reload}}><div className={'workspace '+(compact?'compact':'')}><aside className="sidebar"><Brand/><div className="sideLabel">Workspace</div><nav>{menu.filter(m=>m.path!=='/admin'||user.role==='admin').map(({path:href,label,icon:Icon})=><Link key={href} href={href} title={label} className={path===href?'active':''}><Icon size={18}/><span>{label}</span></Link>)}</nav><button className="collapse" aria-label="Toggle sidebar" onClick={()=>setCompact(!compact)}>{compact?<PanelLeftOpen size={18}/>:<PanelLeftClose size={18}/>}<span>Collapse sidebar</span></button></aside><div className="workMain"><header className="workHeader"><span>Workspace <ChevronRight size={13}/> <strong>{menu.find(m=>m.path===path)?.label}</strong></span><div><Link href="/settings" title="Account settings"><i>{user.name[0].toUpperCase()}</i><span>{user.name}</span></Link><button aria-label="Sign out" title="Sign out" onClick={logout}><LogOut size={16}/></button></div></header>{logoutError&&<Failure message={logoutError}/>}<main className="workBody">{children}</main></div></div></Session.Provider>
}
