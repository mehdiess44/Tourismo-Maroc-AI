import React, {useEffect, useRef, useState} from 'react';
import {createRoot} from 'react-dom/client';
import TripPlanner, {type Place} from './TripPlanner';
import {api} from './api';
import './style.css';

type Entity = {
  id:string; name:string; kind:string; aliases:string[]; related:string[];
  published_hours?:{text:string;url:string;checked_on:string};
  facts:{text:string;url:string;passage:string;checked_on?:string}[];
};
type Recognition = {status:string;candidates:{id:string;score:number}[]};
export function App(){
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
  const [catalogError,setCatalogError] = useState('');
  const [catalogPending,setCatalogPending] = useState(true);
  const [entityPending,setEntityPending] = useState(false);
  const [manualQuery,setManualQuery] = useState('');
  const photoRevision = useRef(0);
  const photoController = useRef<AbortController|null>(null);
  const entityRevision = useRef(0);
  function loadPlaces(){
    setPlacesError('');
    api<Record<string,Place>>('/places')
      .then(points=>{setPlaces(points);if(!Object.keys(points).length)setPlacesError('Le réseau piéton est indisponible.');})
      .catch(()=>setPlacesError('Les lieux de promenade sont indisponibles.'));
  }
  function loadCatalog(){
    setCatalogPending(true);
    setCatalogError('');
    api<Entity[]>('/catalog').then(setItems)
      .catch(()=>setCatalogError('Connexion au catalogue impossible.'))
      .finally(()=>setCatalogPending(false));
  }
  useEffect(()=>{loadCatalog();loadPlaces();return ()=>{photoController.current?.abort();};},[]);
  const normalize = (v:string) => v.normalize('NFD').replace(/\p{Diacritic}/gu,'').toLowerCase();
  const visible = items.filter(item=>[item.name,...item.aliases].some(name=>normalize(name).includes(normalize(query.trim()))));
  const manualVisible = items.filter(item=>[item.name,...item.aliases].some(name=>normalize(name).includes(normalize(manualQuery.trim()))));
  function clearPhoto(){
    photoRevision.current++;
    photoController.current?.abort();
    photoController.current=null;
    setPending(false);setResult(null);setError('');
  }
  async function submitPhoto(event:React.FormEvent<HTMLFormElement>){
    event.preventDefault();
    if(photoController.current)return;
    const form = new FormData(event.currentTarget);
    const revision=++photoRevision.current;
    const controller=new AbortController();
    photoController.current=controller;
    setError('');setPending(true);setResult(null);
    try {
      const response=await api<Recognition>('/recognitions',{method:'POST',body:form,signal:controller.signal});
      if(revision===photoRevision.current)setResult(response);
    } catch (err) {
      if(revision===photoRevision.current)setError((err as Error).message);
    } finally {
      if(revision===photoRevision.current){photoController.current=null;setPending(false);}
    }
  }
  async function open(id:string){
    clearPhoto();
    const revision=++entityRevision.current;
    setTab('catalog');setSelected(null);setEntityPending(true);setError('');
    try {
      const entity=await api<Entity>(`/entities/${encodeURIComponent(id)}`);
      if(revision===entityRevision.current)setSelected(entity);
    } catch(err){if(revision===entityRevision.current)setError((err as Error).message);}
    finally{if(revision===entityRevision.current)setEntityPending(false);}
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
        <button key={id} aria-current={tab===id?'page':undefined} onClick={()=>{if(id!=='photo')clearPhoto();setTab(id);setError('');}}>{label}</button>)}</nav>
      {error && <p role="alert" className="notice">{error}</p>}
      {tab==='catalog' && <div className="split">
        <section><h2>Monuments et artisanat</h2><label>Rechercher dans le catalogue<input value={query} onChange={e=>setQuery(e.target.value)} placeholder="Nom ou autre appellation"/></label>
          {catalogError && <p role="alert" className="notice">{catalogError} <button onClick={loadCatalog}>Réessayer</button></p>}
          <div className="cards">{visible.map(item=><button key={item.id} className="card" onClick={()=>open(item.id)} aria-pressed={selected?.id===item.id}><small>{item.kind}</small>{item.name}</button>)}</div>
          {catalogPending && <p role="status">Chargement du catalogue…</p>}
          {!visible.length && !catalogPending && !catalogError && (items.length
            ? <p>Aucune fiche trouvée. Modifiez votre recherche.</p>
            : <p>Aucune fiche trouvée. <button onClick={loadCatalog}>Recharger le catalogue</button></p>)}</section>
        <section className="panel" aria-busy={entityPending}>{entityPending?<p role="status">Chargement de la fiche…</p>:selected ? <><h2>{selected.name}</h2>{selected.facts.length?selected.facts.map(fact=><div className="fact" key={fact.text}><p>{fact.text}</p><a href={fact.url}>{fact.passage}</a>{fact.checked_on && <small>Source consultée le {fact.checked_on}</small>}</div>):<p>Les faits de cette fiche sont en cours de documentation.</p>}
          {selected.kind==='artisanat' && <p>Une photo seule ne permet pas de vérifier l’origine ou l’authenticité de l’objet.</p>}
          {selected.published_hours && <p>Horaires affichés par la source · {selected.published_hours.text}. <a href={selected.published_hours.url}>Source consultée le {selected.published_hours.checked_on}</a></p>}
          {places[selected.id] && <p><button onClick={()=>startTrip(selected.id)}>Partir de ce lieu</button></p>}
          {selected.related.map(id=><button key={id} onClick={()=>open(id)}>{items.find(i=>i.id===id)?.name??id}</button>)}</>:<><h2>Fiche patrimoniale</h2><p>Sélectionnez un lieu ou une famille artisanale pour consulter sa fiche et ses sources.</p></>}</section>
      </div>}
      {tab==='photo' && <div className="split"><form className="panel" onSubmit={submitPhoto}><h2>Identifier une photo</h2>
        <p>Le modèle pilote couvre Bab Mansour et Héri es-Souani. Le catalogue donne accès aux douze fiches.</p>
        <label>Type de sujet<select name="kind" onChange={clearPhoto}><option value="monument">Monument</option><option value="artisanat">Artisanat</option></select></label>
        <label>Photo <small>JPEG, PNG ou WebP · 5 Mio maximum</small><input type="file" name="photo" accept="image/jpeg,image/png,image/webp" onChange={clearPhoto} required/></label>
        <button className="primary" disabled={pending}>{pending?'Analyse en cours…':'Analyser la photo'}</button></form>
        <section className="panel" aria-live="polite" aria-busy={pending}><h2>Résultat de la recherche</h2>
          {pending && <p role="status">Analyse en cours…</p>}
          {result && <p>{result.status==='unavailable'?'Le modèle visuel est indisponible. Choisissez une fiche manuellement.':result.status==='uncertain'?'Identification incertaine. Vérifiez les candidats ou corrigez le choix.':'Vérifiez et confirmez le candidat proposé.'}</p>}
          {result?.candidates.map(candidate=><button key={candidate.id} className="candidate" onClick={()=>open(candidate.id)}>Confirmer {items.find(i=>i.id===candidate.id)?.name??candidate.id}</button>)}
          <label>Corriger ou rechercher une fiche<input value={manualQuery} onChange={e=>setManualQuery(e.target.value)} placeholder="Nom ou alias"/></label>
          {manualQuery.trim() && <div className="manual-results">{manualVisible.map(item=><button key={item.id} onClick={()=>open(item.id)}>{item.name}</button>)}{catalogPending ? <p role="status">Chargement du catalogue…</p> : catalogError ? <p role="alert">{catalogError} <button onClick={loadCatalog}>Réessayer</button></p> : !manualVisible.length && <p>Aucune fiche trouvée.</p>}</div>}
          <button onClick={()=>{clearPhoto();setTab('catalog');}}>Parcourir les douze fiches</button>
        </section></div>}
      {tab==='trip' && <TripPlanner key={tripEntry} places={places} placesError={placesError}
        reloadPlaces={loadPlaces} departureId={tripDeparture}/>}
    </main><footer>Tourismo AI · Pilote de Meknès</footer>
  </>;
}

const root=document.getElementById('root');
if(root)createRoot(root).render(<App/>);
