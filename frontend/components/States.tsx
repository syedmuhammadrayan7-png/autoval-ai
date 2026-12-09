import {LoaderCircle, CircleAlert, Inbox} from 'lucide-react';
export function Busy({text='Loading workspace…'}:{text?:string}){return <p className="state" role="status"><LoaderCircle className="spin" size={18}/>{text}</p>}
export function Failure({message,retry}:{message:string,retry?:()=>void}){return <div className="state error" role="alert"><CircleAlert size={17}/>{message}{retry&&<button onClick={retry}>Try again</button>}</div>}
export function Empty({children}:{children:React.ReactNode}){return <div className="state"><Inbox size={20}/>{children}</div>}
