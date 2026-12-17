import { useState, useRef } from 'react';
import { interests, type Trip, type Route, type Places } from './api';
import { Icon } from './ui';
import MapView from './MapView';

type Props = {
  trip: Trip;
  route: Route;
  places: Places;
  edit: () => void;
  restart: () => void;
  open: (id: string) => void;
};
export default function Itinerary({ trip, route, places, edit, restart, open }: Props) {
  const [selected, select] = useState(0);
  const [expanded, expand] = useState(true);
  const list = useRef<HTMLOListElement>(null);
  const { steps, warnings, minutes, meters } = route;
  const end = steps.at(-1)?.end;
  const reserves = [...new Set([trip.departure, ...steps.map((s) => s.id)])].filter((id) =>
    ['agdal', 'qara', 'heri-es-souani'].includes(id),
  );
  const totals = (
    [
      ['walk', 'Marche'],
      ['visit', 'Visite'],
      ['wait', 'Attente'],
    ] as const
  ).map(([key, label]) => {
    const value = steps.reduce((sum, s) => sum + s[key], 0);
    return Number.isFinite(value) ? (
      <span key={key}>
        {label} <strong>{value} min</strong>
      </span>
    ) : null;
  });
  return (
    <section className="route">
      <div className="eyebrow">Itinéraire à pied</div>
      <h1 tabIndex={-1}>Votre promenade</h1>
      <p>
        {trip.day.split('-').reverse().join('/')} · {trip.start} · {trip.hours} h à {trip.speed}{' '}
        km/h {trip.interests.map((key) => ' · ' + interests[key])}
      </p>
      {trip.required.length > 0 && (
        <p>Visites obligatoires · {trip.required.map((id) => places[id].name).join(', ')}</p>
      )}
      <div className="metrics">
        <strong>{minutes} min</strong>
        {meters != null && <strong>{meters} m</strong>}
        {totals}
        {end && (
          <span>
            Fin <strong>{end.slice(11, 16)}</strong>
          </span>
        )}
        <span>
          Temps restant <strong>{trip.hours * 60 - minutes} min</strong>
        </span>
      </div>
      <div className="columns">
        <div className="mapPanel">
          <MapView
            route={route}
            selected={selected}
            onSelect={(i) => {
              select(i);
              expand(true);
              requestAnimationFrame(() =>
                list.current?.children[i]?.scrollIntoView?.({ block: 'nearest' }),
              );
            }}
          />
          <small>Durées estimées sur le réseau piéton pilote. Vérifiez les accès sur place.</small>
        </div>
        <div>
          <button className="primary" onClick={edit}>
            Modifier ma promenade
          </button>
          <button
            className="toggleSteps"
            aria-expanded={expanded}
            aria-controls="stops"
            onClick={() => expand(!expanded)}
          >
            {expanded ? 'Masquer' : 'Afficher'} les étapes
          </button>
          <ol id="stops" className="stops" data-folded={!expanded} ref={list}>
            {[{ id: trip.departure, name: places[trip.departure].name }, ...steps].map(
              ({ name, id }, i) => {
                const step = steps[i - 1];
                return (
                  <li key={i} className={selected === i ? 'selected' : ''}>
                    <button
                      className="step"
                      aria-pressed={selected === i}
                      onClick={() => select(i)}
                    >
                      <b>{i || 'D'}</b>
                      <span>
                        <small>
                          {!i ? 'Départ' : i === steps.length ? 'Arrivée' : 'Étape ' + i} ·{' '}
                          {step ? step.start?.slice(11, 16) : trip.start}
                        </small>
                        {name}
                      </span>
                    </button>
                    {step && (
                      <>
                        <small>
                          Marche {step.walk} min · Visite {step.visit} min · Attente {step.wait} min
                        </small>
                        {step.reason && <p>{step.reason}</p>}
                      </>
                    )}
                    <button
                      className="link"
                      aria-label={'Consulter la fiche de ' + name}
                      onClick={() => open(id)}
                    >
                      Consulter la fiche <Icon name="arrow" />
                    </button>
                  </li>
                );
              },
            )}
          </ol>
          {!!warnings?.length && (
            <aside className="warnings">
              <h2>Avant de partir</h2>
              {warnings.map((w) => (
                <p key={w}>{w}</p>
              ))}
            </aside>
          )}
          {reserves.length > 0 && (
            <p className="notice">
              Accès piéton à vérifier pour {reserves.map((id) => places[id]?.name ?? id).join(', ')}
              .
            </p>
          )}
          <button onClick={restart}>Recommencer avec une nouvelle photo</button>
        </div>
      </div>
    </section>
  );
}
