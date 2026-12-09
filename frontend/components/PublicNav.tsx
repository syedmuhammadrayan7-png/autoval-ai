import Link from 'next/link';
import {LayoutDashboard} from 'lucide-react';
import Brand from './Brand';
export default function PublicNav({active='Showroom'}:{active?:string}){return <header className="publicNav"><Brand/><nav aria-label="Public navigation">{[['Showroom','/'],['How it works','/about-model'],['Performance','/metrics']].map(([label,url])=><Link href={url} key={url} aria-current={active===label?'page':undefined}>{label}</Link>)}</nav><Link className="navLaunch" href="/dashboard"><LayoutDashboard size={15}/><span>Workspace</span></Link></header>}
