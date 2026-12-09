export type User={id:string,name:string,email:string,role:'user'|'admin',active:boolean};
export type Specs={brand:string,year:number,km_driven:number,fuel:string,transmission:string,owner:string,engine_cc:number,power_bhp:number};
export type Prediction={id:string,amount:number,currency:string,timestamp:string,version:string,specs:Specs,user_id:string};
export type Vehicle={id:string,name:string,specs:Specs,paint:string,timestamp:string};
export type Page<T>={items:T[],total:number};
export const defaults:Specs={brand:'Maruti',year:2015,km_driven:60000,fuel:'Petrol',transmission:'Manual',owner:'First Owner',engine_cc:1197,power_bhp:82};
export const brands='Ambassador|Ashok Leyland|Audi|BMW|Chevrolet|Daewoo|Datsun|Fiat|Force|Ford|Honda|Hyundai|Isuzu|Jaguar|Jeep|Kia|Land Rover|Lexus|MG|Mahindra|Maruti|Mercedes-Benz|Mitsubishi|Nissan|Opel|Peugeot|Renault|Skoda|Tata|Toyota|Volkswagen|Volvo'.split('|');
export const money=(v:number)=>new Intl.NumberFormat('en-IN',{style:'currency',currency:'INR',maximumFractionDigits:0}).format(v);
let access='';
let refreshing:Promise<boolean>|undefined;
export function remember(token:string){access=token;localStorage.setItem('autoval.session','1')}
export function forget(){access='';localStorage.removeItem('autoval.session')}
async function refresh(){
  if(!localStorage.getItem('autoval.session'))return false;
  if(!refreshing)refreshing=(async()=>{
    const res=await fetch('/api/refresh',{method:'POST'});
    if(res.status===401){forget();return false}
    if(!res.ok)throw Error('Session service unavailable. Try again.');
    remember((await res.json()).access_token);return true;
  })().finally(()=>{refreshing=undefined});
  return refreshing;
}
export class ApiError extends Error{constructor(message:string,public status:number){super(message)}}
export async function api<T>(path:string,options:RequestInit={},privateRoute=true):Promise<T>{
  if(privateRoute&&!access&&!await refresh())throw new ApiError('Sign in to continue',401);
  const send=()=>fetch('/api'+path,{...options,cache:'no-store',headers:{...(options.body&&!(options.body instanceof URLSearchParams)?{'Content-Type':'application/json'}:{}),...(access?{Authorization:'Bearer '+access}:{}),...options.headers}});
  let res=await send();
  if(privateRoute&&res.status===401&&await refresh())res=await send();
  if(!res.ok){const body=await res.json().catch(()=>({}));if(privateRoute&&res.status===401){forget();window.dispatchEvent(new Event('autoval:expired'))}throw new ApiError(typeof body.detail==='string'?body.detail:'Request failed. Please try again.',res.status)}
  return res.status===204?undefined as T:res.json();
}
export const json=(method:string,body:unknown)=>({method,body:JSON.stringify(body)});
