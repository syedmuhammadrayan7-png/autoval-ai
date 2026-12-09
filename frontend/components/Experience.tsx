'use client';
import {useCallback,useLayoutEffect,useRef,useState} from 'react';
import {ScrollTimeline} from './three/ScrollTimeline';
import dynamic from 'next/dynamic';
import Link from 'next/link';
import {ArrowUpRight, ChevronLeft, ChevronRight, Mouse, Orbit, ScanLine, Plus} from 'lucide-react';
import gsap from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';
const Showroom=dynamic(()=>import('./three/Showroom'),{ssr:false});
const chapters=[
  {name:'Signature',label:'Vehicle valuation',title:'Know your',em:'vehicle\'s worth.',body:'Estimate your vehicle’s resale value with a model trained on Indian used-car listings.'},
  {name:'Awakening',label:'Form & proportion',title:'Form follows',em:'performance.',body:'Follow the bodywork from the low front fascia to the sculpted side profile.'},
  {name:'Profile',label:'Valuation inputs',title:'Beneath the',em:'silhouette.',body:'Explore the specifications our model uses to read a vehicle.'},
  {name:'Engineering',label:'Inside the intelligence',title:'Engineering',em:'an estimate.',body:'Trace a valuation from the original listing to a tested regression model.'},
  {name:'Intelligence',label:'Model intelligence',title:'Performance,',em:'measured.',body:'The model was evaluated on 1,360 held-out listings. Explore the observed prices, predictions and errors.'},
  {name:'Horizon',label:'Your vehicle. Your value.',title:'Your vehicle.',em:'Your valuation.',body:'Enter your specifications, explore the estimate and build your garage.'}
];
const inputs=[['Year','Vehicle age uses the 2020 dataset reference year.'],['Power','Maximum engine output is measured in brake horsepower.'],['Mileage','Distance travelled is measured in kilometres.']];
export default function Experience(){
  const track=useRef<HTMLDivElement>(null);
  const [timeline]=useState(()=>new ScrollTimeline());
  const [active,setActive]=useState(0),[feature,setFeature]=useState(0);
  const chapter=chapters[active];
  useLayoutEffect(()=>{
    const root=track.current;
    const lettering=root?.querySelector<HTMLElement>('.signatureType');
    if(!root || !lettering)return;
    gsap.registerPlugin(ScrollTrigger);
    const media=gsap.matchMedia();
    media.add({mobile:'(max-width:700px)',desktop:'(min-width:701px)',reduce:'(prefers-reduced-motion:reduce)'},context=>{
      const mobile=context.conditions?.mobile;
      const motion=gsap.timeline({paused:true,defaults:{ease:'sine.inOut'}});
      if(!context.conditions?.reduce){
        motion.to(lettering,{scale:.34,x:'21vw',y:mobile?'0vh':'1vh',rotation:-12,duration:.095},0)
          .to(lettering,{scale:mobile ? .21 : .13,x:mobile?'45vw':'47vw',y:mobile?'4vh':'11vh',rotation:-90,letterSpacing:'-.035em',duration:.09},.095);
      }
      motion.to(lettering,{opacity:0,duration:.075},.22);
      const sync=(trigger:ScrollTrigger)=>{
        const p=trigger.progress;
        timeline.sample(p);
        motion.time(Math.min(p,motion.duration()));
        root.style.setProperty('--signature',String(1-gsap.utils.clamp(0,1,p*5)));
        setActive(Math.round(p*5));
      };
      const trigger=ScrollTrigger.create({trigger:root,start:'top top',end:'bottom bottom',onUpdate:sync,onRefresh:sync});
      sync(trigger);
      const restore=()=>trigger.refresh();
      window.addEventListener('pageshow',restore);
      return ()=>{window.removeEventListener('pageshow',restore);trigger.kill();motion.kill()};
    });
    return ()=>media.revert();
  },[timeline]);
  const go=useCallback((index:number)=>{if(!track.current)return;const max=track.current.offsetHeight-window.innerHeight;window.scrollTo({top:max*index/5,behavior:window.matchMedia('(prefers-reduced-motion: reduce)').matches?'instant':'smooth'})},[]);
  return <main ref={track} className="storyTrack"><div className="storyStage">
    <div className="studioWash"/><div aria-hidden="true" className="signatureType">Ferrari 458</div><div className="sceneSurface"><Showroom progress={active/5} timeline={timeline}/></div><div className="sceneScrim"/>
    <div className="stageInside">

    <section key={active} className={'heroCopy chapter'+active} aria-label={chapter.name}>
      <div className="eyebrow"><span className="line"/> {chapter.label}</div>
      <h1>{chapter.title}<br/><em>{chapter.em}</em></h1><p>{chapter.body}</p>
      {active===0 && <div className="heroActions"><Link className="button accent" href="/dashboard">Discover your value <ArrowUpRight size={17}/></Link><button className="textAction" onClick={()=>go(1)}><span className="circle"><ChevronRight size={14}/></span>Explore the showroom</button></div>}
      {active===2 && <div className="features"><div>{inputs.map(([word],i)=><button aria-pressed={feature===i} key={word} onClick={()=>setFeature(i)}><Plus size={12}/>{word}</button>)}</div><small>{inputs[feature][1]}</small></div>}
      {(active===3 || active===4) && <ol className="stages">{['Gather','Clean','Engineer','Train','Evaluate'].map((s,i)=><li className={active===4 || i<3?'lit':''} key={s}>{s}</li>)}</ol>}
      {active===4 && <Link className="button quiet" href="/metrics">View model performance <ArrowUpRight size={16}/></Link>}
      {active===5 && <Link className="button accent" href="/dashboard">Launch AI Workspace <ArrowUpRight size={16}/></Link>}
    </section>
    <div className="specPlate"><ScanLine size={17}/><div><small>Showroom vehicle</small><strong>Ferrari 458</strong><Link href="/credits"><small>Asset credits</small></Link></div></div>
    <div className="chapterDesk"><div className="railMeta"><span><Orbit size={15}/> Cinematic sequence</span><span className="railIndex">{String(active+1).padStart(2,'0')} <b>/ 06</b></span></div>
      <nav aria-label="Showroom chapters" className="chapterRail">{chapters.map((c,i)=><button className={i===active?'selected':''} onClick={()=>go(i)} key={c.name} aria-current={i===active?'step':undefined}><i/>{c.name}</button>)}</nav>
      <div className="railFooter"><span><Mouse size={14}/> Scroll to explore</span><span className="railControls"><button aria-label="Previous chapter" disabled={active===0} onClick={()=>go(active-1)}><ChevronLeft size={16}/></button><button aria-label="Next chapter" disabled={active===5} onClick={()=>go(active+1)}><ChevronRight size={16}/></button></span></div>
    </div></div>
  </div></main>
}
