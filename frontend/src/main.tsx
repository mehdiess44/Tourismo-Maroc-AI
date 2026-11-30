import React, {useEffect, useRef, useState} from 'react';
import {createRoot} from 'react-dom/client';
import TripPlanner, {type Place} from './TripPlanner';
import {api} from './api';
import './style.css';

type Entity = {
  id:string; name:string; kind:string; aliases:string[]; related:string[];
  published_hours?:{text:string;url:string;checked_on:string};
  facts:{text:string;url:string;passage:string}[];
};
type Recognition = {status:string;candidates:{id:string;score:number}[]};
function App(){
  const [tab,setTab] = useState('catalog');
  const [items,setItems] = useState<Entity[]>([]);
  const [places,setPlaces] = useState<Record<string,Place>>({});
  const [query,setQuery] = useState('');
  const [selected,setSelected] = useState<Entity|null>(null);
  const [result,setResult] = useState<Recognition|null>(null);
  const [placesError,setPlacesError] = useState('');
  const [tripEntry,setTripEntry] = useState(0);
  const [tripDeparture,setTripDeparture] = useState('');
  const [pending,setPending] = useState(false);
  const [error,setError] = useState('');
  function loadPlaces(){
    setPlacesError('');
    api<Record<string,Place>>('/places')
      .then(points=>{setPlaces(points);if(!Object.keys(points).length)setPlacesError('Le réseau piéton est indisponible.');})
      .catch(()=>setPlacesError('Les lieux de promenade sont indisponibles.'));
  }
  useEffect(()=>{
    api<Entity[]>('/catalog').then(setItems)
      .catch(()=>setError('Connexion au catalogue impossible. Rechargez la page pour réessayer.'));
    loadPlaces();
  },[]);
  const normalize = (v:string) => v.normalize('NFD').replace(/\p{Diacritic}/gu,'').toLowerCase();
  const visible = items.filter(item=>[item.name,...item.aliases].some(name=>normalize(name).includes(normalize(query.trim()))));
  async function submitPhoto(event:React.FormEvent<HTMLFormElement>){
    event.preventDefault();
    if(pending)return;
    const form = new FormData(event.currentTarget);
    setError('');setPending(true);setResult(null);
    try {
      setResult(await api<Recognition>('/recognitions',{method:'POST',body:form}));
    } catch (err) {setError((err as Error).message);}
    finally {setPending(false);}
  }
  function open(id:string){
    setSelected(items.find(item=>item.id===id)??null);setTab('catalog');setError('');
  }
  function startTrip(identifier:string){
    setTripDeparture(identifier);
    setTripEntry(value=>value+1);
    setTab('trip');
    setError('');
  }
  return <>
    <header><div className="brand"><span aria-hidden="true">✦</span> Tourismo AI</div><span>Guide de Meknès</span></header>
    <section className="hero"><div><p className="location">MÉDINA DE MEKNÈS</p><h1>Explorez Meknès</h1><p>Découvrez ses monuments et son artisanat, puis composez votre promenade à pied.</p></div></section>
    <main>
      <nav aria-label="Fonctions du guide">{[['catalog','Catalogue'],['photo','Identifier une photo'],['trip','Créer une promenade']].map(([id,label])=>
        <button key={id} aria-current={tab===id?'page':undefined} onClick={()=>{setTab(id);setError('');}}>{label}</button>)}</nav>
      {error && <p role="alert" className="notice">{error}</p>}
      {tab==='catalog' && <div className="split">
        <section><h2>Monuments et artisanat</h2><label>Rechercher dans le catalogue<input value={query} onChange={e=>setQuery(e.target.value)} placeholder="Nom ou autre appellation"/></label>
          <div className="cards">{visible.map(item=><button key={item.id} className="card" onClick={()=>open(item.id)} aria-pressed={selected?.id===item.id}><small>{item.kind}</small>{item.name}</button>)}</div>
          {!visible.length && <p>Aucune fiche trouvée.</p>}</section>
        <section className="panel">{selected ? <><h2>{selected.name}</h2>{selected.facts.length?selected.facts.map(fact=><div className="fact" key={fact.text}><p>{fact.text}</p><a href={fact.url}>{fact.passage}</a></div>):<p>Les faits de cette fiche sont en cours de documentation.</p>}
          {selected.published_hours && <p>Horaires affichés par la source · {selected.published_hours.text}. <a href={selected.published_hours.url}>Source consultée le {selected.published_hours.checked_on}</a></p>}
          {places[selected.id] && <p><button onClick={()=>startTrip(selected.id)}>Partir de ce lieu</button></p>}
          {selected.related.map(id=><button key={id} onClick={()=>open(id)}>{items.find(i=>i.id===id)?.name??id}</button>)}</>:<><h2>Fiche patrimoniale</h2><p>Sélectionnez un lieu ou une famille artisanale pour consulter sa fiche et ses sources.</p></>}</section>
      </div>}
      {tab==='photo' && <div className="split"><form className="panel" onSubmit={submitPhoto}><h2>Identifier une photo</h2>
        <label>Type de sujet<select name="kind"><option value="monument">Monument</option><option value="artisanat">Artisanat</option></select></label>
        <label>Photo <small>JPEG, PNG ou WebP · 5 Mio maximum</small><input type="file" name="photo" accept="image/jpeg,image/png,image/webp" required/></label>
        <button className="primary" disabled={pending}>{pending?'Analyse en cours…':'Analyser la photo'}</button></form>
        <section className="panel" aria-live="polite"><h2>Résultat de la recherche</h2>
          {result && <p>{result.status==='unavailable'?'Le modèle visuel est indisponible.':result.status==='uncertain'?'Identification incertaine. Vérifiez les candidats.':'Vérifiez et confirmez le candidat proposé.'}</p>}
          {result?.candidates.map(candidate=><button key={candidate.id} className="candidate" onClick={()=>open(candidate.id)}>{items.find(i=>i.id===candidate.id)?.name??candidate.id} <small>Score {candidate.score.toFixed(2)}</small></button>)}
          <button onClick={()=>setTab('catalog')}>Choisir une fiche manuellement</button>
        </section></div>}
      {tab==='trip' && <TripPlanner key={tripEntry} places={places} placesError={placesError}
        reloadPlaces={loadPlaces} departureId={tripDeparture}/>}
    </main><footer>Tourismo AI · Pilote de Meknès</footer>
  </>;
}

createRoot(document.getElementById('root')!).render(<App/>);
