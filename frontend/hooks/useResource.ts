'use client';
import {useCallback,useEffect,useState} from 'react';
import {ApiError,api} from '../lib/api';
export function useResource<T>(path:string){
  const [revision,setRevision]=useState(0);
  const [state,setState]=useState<{key:string,data?:T,error?:string,status?:number}>({key:''});
  const key=path+'#'+revision;
  useEffect(()=>{let alive=true;api<T>(path).then(data=>{if(alive)setState({key,data})}).catch((e:Error)=>{if(alive)setState({key,error:e.message,status:e instanceof ApiError?e.status:0})});return ()=>{alive=false}},[path,key]);
  const reload=useCallback(()=>setRevision(r=>r+1),[]);
  return {...(state.key===key?state:{}),loading:state.key!==key,reload};
}
