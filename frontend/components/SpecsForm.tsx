import {brands, Specs} from '../lib/api';
const choices={brand:brands,fuel:['Petrol','Diesel','CNG','LPG'],transmission:['Manual','Automatic'],owner:['First Owner','Second Owner','Third Owner','Fourth & Above Owner','Test Drive Car']};
const numbers=[['year','Manufacturing year',1983,2020,1],['km_driven','Distance driven (km)',0,500000,1],['engine_cc','Displacement (cc)',500,4000,1],['power_bhp','Max power (bhp)',10,450,.01]] as const;
export default function SpecsForm({value,change}:{value:Specs,change:(v:Specs)=>void}){
  return <div className="formGrid">{(Object.keys(choices) as (keyof typeof choices)[]).map(key=><label key={key}>{{brand:'Manufacturer',fuel:'Fuel type',transmission:'Transmission',owner:'Ownership'}[key]}<select value={value[key]} onChange={e=>change({...value,[key]:e.target.value})}>{choices[key].map(o=><option key={o}>{o}</option>)}</select></label>)}{numbers.map(([key,label,min,max,step])=><label key={key}>{label}<input type="number" min={min} max={max} step={step} required value={Number.isFinite(value[key])?value[key]:''} onChange={e=>change({...value,[key]:e.target.valueAsNumber})}/></label>)}</div>
}
