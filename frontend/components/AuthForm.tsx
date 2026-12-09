'use client';
import {FormEvent,useState} from 'react';
import Link from 'next/link';
import {ArrowUpRight,ChevronLeft,Eye,EyeOff} from 'lucide-react';
import {api,json,remember} from '../lib/api';
import Brand from './Brand';
import { Failure } from './States';
const paths=['/dashboard','/garage','/history','/metrics','/settings','/admin'];
export default function AuthForm({register=false}:{register?:boolean}){
  const [name,setName]=useState(''),[email,setEmail]=useState(''),[password,setPassword]=useState(''),[visible,setVisible]=useState(false),[busy,setBusy]=useState(false),[error,setError]=useState('');
  async function submit(e:FormEvent){e.preventDefault();setError('');setBusy(true);try{
    if(register)await api('/register',json('POST',{name,email,password}),false);
    const result=await api<{access_token:string}>('/token',{method:'POST',body:new URLSearchParams({username:email,password})},false);
    remember(result.access_token);
    const next=new URLSearchParams(location.search).get('next')||'/dashboard';
    location.assign(paths.includes(next)?next:'/dashboard');
  }catch(e){setError((e as Error).message);setBusy(false)}}
  return <main className="authGrid"><aside className="authArt"><Brand/><div><div className="eyebrow"><span className="line"/> Automotive intelligence</div><h2>Know its <em>worth.</em></h2></div><Link href="/credits">Ferrari 458 · Asset credits</Link></aside><section className="authPanel"><Link href="/" className="back"><ChevronLeft size={16}/> Showroom</Link><div className="authInner"><div className="eyebrow"><span className="line"/> AI workspace</div><h1>{register?'Create an account':'Welcome back'}</h1><p>{register?'Build your garage and explore vehicle valuations.':'Sign in to your valuation workspace.'}</p><form onSubmit={submit}>{register&&<label>Full name<input autoComplete="name" minLength={2} maxLength={80} value={name} onChange={e=>setName(e.target.value)} required/></label>}<label>Email address<input type="email" autoComplete="email" value={email} onChange={e=>setEmail(e.target.value)} required/></label><label>Password<span className="passwordField"><input autoComplete={register?'new-password':'current-password'} type={visible?'text':'password'} value={password} onChange={e=>setPassword(e.target.value)} minLength={register?10:1} maxLength={128} pattern={register?'(?=.*[a-z])(?=.*[A-Z])(?=.*[0-9]).{10,}':undefined} title={register?'At least 10 characters including upper and lowercase letters and a number':undefined} required/><button type="button" aria-label={visible?'Hide password':'Show password'} onClick={()=>setVisible(!visible)}>{visible?<EyeOff size={16}/>:<Eye size={16}/>}</button></span></label>{register&&<small>Use 10 or more characters, including uppercase, lowercase and a number.</small>}{error&&<Failure message={error}/>}<button className="button accent" disabled={busy}>{busy?'Please wait…':register?'Create account':'Sign in'} <ArrowUpRight size={16}/></button></form><p className="switchAuth">{register?'Already registered?':'New to AutoVal AI?'} <Link href={register?'/login':'/register'}>{register?'Sign in':'Create an account'}</Link></p></div></section></main>
}
