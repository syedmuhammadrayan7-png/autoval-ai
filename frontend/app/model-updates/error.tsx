'use client';
import PublicNav from '../../components/PublicNav';
export default function ErrorPage({reset}:{reset:()=>void}){return <><PublicNav active="Release notes"/><main className="editorial"><h1>Release feed unavailable</h1><p>The model release service could not be reached.</p><button className="button quiet" onClick={reset}>Try again</button></main></>}