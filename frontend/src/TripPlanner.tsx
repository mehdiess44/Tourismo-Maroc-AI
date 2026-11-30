import {useEffect, useRef, useState, type FormEvent} from 'react';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';
import {api} from './api';

type Point = [number, number];
export type Place = {name: string; position: Point};
type Route = {
  status: string; reason?: string; warnings: string[]; minutes?: number;
  geometry?: Point[]; departure_position?: Point;
  steps: {id: string; name: string; position: Point; start: string; end: string; walk: number; wait: number; visit: number}[];
};

const interests = [['architecture', 'Architecture'], ['histoire', 'Histoire'], ['musees', 'Musées'], ['artisanat', 'Artisanat']];
const accessReserves = new Set(['agdal', 'qara', 'heri-es-souani']);

function MapView({route, places}: {route: Route | null; places: Record<string, Place>}) {
  const container = useRef<HTMLDivElement>(null);
  const [mapError, setMapError] = useState('');
  const [retry, setRetry] = useState(0);

  useEffect(() => {
    setMapError('');
    const controller = new AbortController();
    const map = L.map(container.current!, {scrollWheelZoom: false}).setView([33.893, -5.563], 15);
    const markers = L.layerGroup().addTo(map);
    function label(position: Point, name: string, color: string) {
      const popup = document.createElement('span');
      popup.textContent = name;
      L.circleMarker(position, {radius: 6, color: '#fff', weight: 2, fillColor: color, fillOpacity: 1})
        .bindPopup(popup).addTo(markers);
    }

    if (route?.status === 'ok' && route.geometry?.length) {
      const line = L.polyline(route.geometry, {color: '#aa492a', weight: 5}).addTo(markers);
      if (route.departure_position) label(route.departure_position, 'Départ', '#103e34');
      route.steps.forEach(step => label(step.position, step.name, '#aa492a'));
      map.fitBounds(line.getBounds(), {padding: [24, 24], maxZoom: 17});
    } else {
      Object.values(places).forEach(place => label(place.position, place.name, '#103e34'));
    }

    map.attributionControl.addAttribution('<a href="https://www.openstreetmap.org/copyright">© OpenStreetMap contributors</a>');
    api<GeoJSON.FeatureCollection>('/map', {signal: controller.signal})
      .then(data => {
        if (controller.signal.aborted) return;
        if (!data.features.length) {
          setMapError('Le fond de carte est indisponible.');
          return;
        }
        L.geoJSON(data, {style: {color: '#a9b6a5', weight: 1.5, opacity: .8}}).addTo(map).bringToBack();
      })
      .catch(() => {
        if (!controller.signal.aborted) setMapError('Le fond de carte est indisponible. Les étapes restent consultables.');
      });

    return () => {
      controller.abort();
      map.remove();
    };
  }, [route, places, retry]);

  return <>
    <div className="map" role="region" aria-label="Carte piétonne de Meknès" ref={container}/>
    {mapError && <div className="notice">
      <p role="status">{mapError}</p>
      <button type="button" onClick={() => setRetry(value => value + 1)}>Recharger le fond de carte</button>
    </div>}
  </>;
}

type TripProps = {
  places: Record<string, Place>;
  placesError: string;
  reloadPlaces: () => void;
  departureId: string;
};

export default function TripPlanner({places, placesError, reloadPlaces, departureId}: TripProps) {
  const [departure, setDeparture] = useState(departureId);
  const [route, setRoute] = useState<Route | null>(null);
  const [routeDeparture, setRouteDeparture] = useState('');
  const [error, setError] = useState('');
  const [pending, setPending] = useState(false);
  const inFlight = useRef<AbortController | null>(null);

  useEffect(() => () => inFlight.current?.abort(), []);

  function clearRoute() {
    inFlight.current?.abort();
    inFlight.current = null;
    setPending(false);
    setRoute(null);
    setError('');
  }

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (inFlight.current) return;
    const form = new FormData(event.currentTarget);
    const payload = Object.fromEntries(form);
    const controller = new AbortController();
    inFlight.current = controller;
    setPending(true);
    setRoute(null);
    setError('');
    try {
      const result = await api<Route>('/itineraries', {
        method: 'POST',
        signal: controller.signal,
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({
          ...payload, hours: Number(payload.hours), speed: Number(payload.speed),
          interests: form.getAll('interests'), required: form.getAll('required'),
        }),
      });
      if (inFlight.current === controller) {
        setRouteDeparture(String(payload.departure));
        setRoute(result);
      }
    } catch (err) {
      if (inFlight.current === controller) setError((err as Error).message);
    } finally {
      if (inFlight.current === controller) {
        inFlight.current = null;
        setPending(false);
      }
    }
  }

  const firstPlace = Object.keys(places)[0] ?? '';
  const options = Object.entries(places).map(([id, place]) => <option key={id} value={id}>{place.name}</option>);
  const affected = [...new Set([routeDeparture, ...(route?.steps.map(step => step.id) ?? [])])]
    .filter(id => accessReserves.has(id)).map(id => places[id]?.name ?? id);

  return <div className="split">
    <form className="panel" onSubmit={submit} onChange={clearRoute}>
      <h2>Créer une promenade</h2>
      {placesError && <div className="notice">
        <p role="alert">{placesError}</p>
        <button type="button" onClick={reloadPlaces}>Recharger les lieux</button>
      </div>}
      {!options.length && !placesError && <p role="status">Chargement des lieux…</p>}
      <div className="fields">
        <label>Départ<select name="departure" required value={places[departure] ? departure : firstPlace}
          onChange={event => setDeparture(event.target.value)}>{options}</select></label>
        <label>Arrivée<select name="arrival" required>{options}</select></label>
        <label>Date<input type="date" name="day" required/></label>
        <label>Heure à Meknès<input type="time" name="start" defaultValue="10:00" required/></label>
        <label>Durée maximale<select name="hours" defaultValue="3">
          {[1, 2, 3, 4, 5, 6].map(hours => <option key={hours} value={hours}>{hours} h</option>)}
        </select></label>
        <label>Rythme<select name="speed" defaultValue="4">
          <option value="3">Tranquille · 3 km/h</option><option value="4">Modéré · 4 km/h</option>
          <option value="5">Soutenu · 5 km/h</option>
        </select></label>
      </div>
      <fieldset><legend>Centres d’intérêt</legend>{interests.map(([id, label]) => <label className="check" key={id}>
        <input type="checkbox" name="interests" value={id}/>{label}
      </label>)}</fieldset>
      <details><summary>Étapes obligatoires</summary>{Object.entries(places).map(([id, place]) => <label className="check" key={id}>
        <input type="checkbox" name="required" value={id}/>{place.name}
      </label>)}</details>
      <button className="primary" disabled={pending || !options.length}>
        {pending ? 'Calcul en cours…' : 'Calculer la promenade'}
      </button>
    </form>
    <section className="panel">
      <h2>Votre parcours</h2>
      <MapView places={places} route={route}/>
      <div aria-live="polite" aria-busy={pending}>
        {error ? <p className="notice" role="alert">{error}</p> :
          pending ? <p>Calcul de la promenade en cours…</p> :
          route?.status === 'ok' ? <>
            <h3>{route.minutes} min estimées</h3>
            <p>Fin du parcours à {route.steps.at(-1)?.end.slice(11, 16)}</p>
            <ol>{route.steps.map(step => <li key={step.id}>
              <strong>{step.name}</strong> · {step.start.slice(11, 16)}
              <small>Marche {step.walk} min · Attente {step.wait} min · Visite {step.visit} min</small>
            </li>)}</ol>
            {route.warnings.map(warning => <p className="notice" key={warning}>{warning}</p>)}
            <p>Durées estimées sur le réseau pilote. La praticabilité des accès et passages reste à confirmer.</p>
            {affected.length > 0 && <p className="notice">Accès piéton à vérifier pour {affected.join(', ')}.</p>}
          </> : <p>{route?.reason ?? 'Indiquez votre départ, votre arrivée et le temps disponible.'}</p>}
      </div>
    </section>
  </div>;
}
