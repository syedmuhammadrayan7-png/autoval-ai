import Link from 'next/link';
import PublicNav from '../../components/PublicNav';
import {ArrowUpRight} from 'lucide-react';
export const metadata={title:'The valuation model'};
const stages=[
 ['Gather','The source is version 4 of Nehal Birla’s CarDekho Vehicle Dataset on Kaggle. Each raw record passes a Pydantic schema before cleaning.'],
 ['Clean','Text, units and makes are normalized. Duplicate rows are removed. Outlier boundaries are learned on training records. Missing numerical predictors are imputed inside the fitted pipeline.'],
 ['Engineer','The pipeline derives vehicle age relative to 2020, one-hot encodes make, fuel, transmission and owner, and standardizes numerical features.'],
 ['Train','Ridge, Extra Trees and histogram gradient boosting compete on validation MAE. The selected candidate is refitted on the development data.'],
 ['Evaluate','Identical vehicle specifications stay together across splits. An untouched group holdout measures R², MAE and RMSE. Signed-in users can explore every evaluation point.']
];
export default function Model(){return <><PublicNav active="How it works"/><main className="editorial"><div className="eyebrow"><span className="line"/> Model documentation</div><h1>Inside the <em>valuation.</em></h1><p className="lead">A histogram gradient boosting model estimates historical Indian listing prices from eight inputs: brand, year, odometer, fuel, transmission, ownership, displacement and power.</p><div className="factStrip"><div><small>Source records</small><strong>8,128</strong></div><div><small>Vehicle inputs</small><strong>8</strong></div><div><small>Market</small><strong>India · INR</strong></div></div><div className="editorRows">{stages.map(([title,body])=><section key={title}><h2>{title}</h2><p>{body}</p></section>)}</div><h2>Scope & limitations</h2><p>Estimates describe the historical Indian used-car market. Condition, location, service history and contemporary inflation are outside the model. Rare or luxury specifications have less evidence. Paint changes only the showroom appearance.</p><div className="heroActions"><Link className="button accent" href="/metrics">View model performance <ArrowUpRight size={16}/></Link><a href="https://www.kaggle.com/datasets/nehalbirla/vehicle-dataset-from-cardekho">Dataset source</a><Link href="/model-updates">Model releases</Link></div></main></>}
