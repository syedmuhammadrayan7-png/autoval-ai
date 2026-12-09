'use client';
import {FormEvent,useState} from 'react';
import {useSession} from './Workspace';
import {api,json} from '../lib/api';
import {Failure} from './States';
export default function Settings(){const {user,refresh}=useSession(),[name,setName]=useState(user.name),[busy,setBusy]=useState(false),[error,setError]=useState(''),[saved,setSaved]=useState(false);
  async function submit(e:FormEvent){e.preventDefault();setError('');setBusy(true);try{await api('/me',json('PUT',{name}));setSaved(true);if(name!==user.name)refresh()}catch(e){setError((e as Error).message)}finally{setBusy(false)}}
  return <><div className="eyebrow"><span className="line"/> Account</div><div className="workTitle"><div><h1>Settings</h1><p>Manage your workspace profile.</p></div></div><section className="panel narrow"><h2>Profile details</h2><form onSubmit={submit}><label>Display name<input required minLength={2} maxLength={80} value={name} onChange={e=>{setName(e.target.value);setSaved(false)}}/></label><label>Email address<input readOnly value={user.email}/></label><p>Workspace access · {user.role}</p>{error&&<Failure message={error}/>}<button className="button accent" disabled={busy}>{busy?'Saving…':saved?'Saved':'Save profile'}</button></form></section></>
}
