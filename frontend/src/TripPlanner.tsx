import { Picture } from './media';
import { useState, useEffect, type FormEvent } from 'react';
import { api, interests, type Failure, type Places, type Route, type Trip } from './api';
import { focusTitle, Icon, useTask } from './ui';
import Itinerary from './Itinerary';

export function localNow(date = new Date()) {
  const parts = new Intl.DateTimeFormat('fr-FR', {
    timeZone: 'Africa/Casablanca',
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
    hourCycle: 'h23',
  }).formatToParts(date);
  const get = (type: string) => parts.find((p) => p.type === type)?.value;
  return {
    day: `${get('year')}-${get('month')}-${get('day')}`,
    start: `${get('hour')}:${get('minute')}`,
  };
}
const errors = {
  infeasible: 'Parcours impossible. Adaptez la durée, les lieux ou les étapes obligatoires.',
  no_solution: 'Aucune solution trouvée. Réessayez le calcul.',
  invalid: 'Demande invalide. Vérifiez vos choix.',
  invalid_solution: 'Le parcours calculé n’a pas pu être vérifié. Réessayez.',
  unavailable: 'Service de promenade indisponible. Réessayez plus tard.',
};
export function failureText(result: Failure) {
  const message =
    result.status === 'no_solution' && /limite|interromp|temps écoulé/i.test(result.reason ?? '')
      ? 'Calcul interrompu. Réessayez.'
      : errors[result.status];
  return [message, result.reason, ...(result.warnings ?? [])].filter(Boolean).join(' ');
}
type Props = {
  drafts: Map<string, FormData>;
  showRoute: boolean;
  onResult: () => void;
  departureId: string;
  places: Places;
  open: (id: string) => void;
  restart: () => void;
};
export default function TripPlanner({
  drafts,
  showRoute,
  onResult,
  departureId,
  places,
  open,
  restart,
}: Props) {
  const [draft] = useState(() => drafts.get(departureId));
  const value = (name: string, fallback: string) => String(draft?.get(name) ?? fallback);
  const [departure, setDeparture] = useState(value('departure', departureId));
  const [arrival, setArrival] = useState(value('arrival', ''));
  const [later, setLater] = useState(value('when', 'now') === 'later');
  const [time] = useState(() => localNow());
  const [result, setResult] = useState<{ route: Route; trip: Trip }>();
  const [pending, setPending] = useState(false);
  const [error, setError] = useState('');
  const task = useTask();
  useEffect(() => {
    focusTitle();
  }, [showRoute]);
  const options = Object.entries(places).map(([id, p]) => (
    <option key={id} value={id}>
      {p.name}
    </option>
  ));
  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (pending) return;
    const form = new FormData(event.currentTarget);
    const trip: Trip = {
      departure,
      ...(arrival ? { arrival } : {}),
      hours: Number(form.get('hours')),
      speed: Number(form.get('speed')),
      interests: form.getAll('interests') as Trip['interests'],
      required: form.getAll('required').map(String),
      ...(later ? { day: String(form.get('day')), start: String(form.get('start')) } : localNow()),
    };
    const signal = task.start();
    setPending(true);
    setError('');
    try {
      const route = await api('/itineraries', signal, trip);
      if (signal.aborted) return;
      if (route.status !== 'ok') setError(failureText(route));
      else if (!route.steps?.length || !Number.isFinite(route.minutes))
        setError(errors.invalid_solution);
      else {
        setResult({ route, trip });
        onResult();
      }
    } catch (e) {
      if (!signal.aborted) setError((e as Error).message);
    } finally {
      if (!signal.aborted) setPending(false);
    }
  }
  return (
    <>
      <form
        className="planner"
        hidden={showRoute}
        onSubmit={submit}
        onChange={(event) => {
          setError('');
          const form = event.currentTarget;
          queueMicrotask(() => {
            if (form.isConnected) drafts.set(departureId, new FormData(form));
          });
        }}
      >
        <div className="origin">
          <div className="eyebrow">Préférences</div>
          <h1 tabIndex={-1}>
            Votre promenade depuis <em>{places[departure].name}</em>
          </h1>

          <label>
            Départ
            <select
              name="departure"
              disabled={pending}
              aria-describedby="departure-note"
              value={departure}
              onChange={(e) => {
                setDeparture(e.target.value);
                if (arrival === e.target.value) setArrival('');
              }}
            >
              {options}
            </select>
          </label>
          <small id="departure-note">
            Le trajet jusqu’au point de départ est exclu de la durée choisie.
          </small>
          <div className="originPhoto">
            <Picture id={departure} decorative />
          </div>
        </div>
        <div>
          <fieldset disabled={pending} className="controls">
            <fieldset>
              <legend>De combien de temps disposez-vous ?</legend>
              <div className="choices hours">
                {[1, 2, 3, 4, 5, 6].map((n) => (
                  <label key={n}>
                    <input
                      type="radio"
                      name="hours"
                      value={n}
                      defaultChecked={n === Number(value('hours', '3'))}
                    />
                    {n} h
                  </label>
                ))}
              </div>
            </fieldset>
            <fieldset>
              <legend>Qu’aimeriez-vous découvrir ?</legend>
              <div className="choices interests">
                {Object.entries(interests).map(([key, label]) => (
                  <label key={key}>
                    <input
                      type="checkbox"
                      name="interests"
                      value={key}
                      defaultChecked={draft?.getAll('interests').includes(key) ?? false}
                    />
                    {label}
                  </label>
                ))}
              </div>
            </fieldset>
            <fieldset>
              <legend>À quel rythme souhaitez-vous marcher ?</legend>
              <div className="choices">
                {['Tranquille', 'Normal', 'Rapide'].map((name, i) => (
                  <label key={name}>
                    <input
                      type="radio"
                      name="speed"
                      value={i + 3}
                      defaultChecked={i + 3 === Number(value('speed', '4'))}
                    />
                    {name} · {i + 3} km/h
                  </label>
                ))}
              </div>
            </fieldset>
            <fieldset>
              <legend>Quand souhaitez-vous partir ?</legend>
              <label>
                <input
                  type="radio"
                  name="when"
                  value="now"
                  checked={!later}
                  onChange={() => setLater(false)}
                />
                Maintenant
              </label>
              <label>
                <input
                  type="radio"
                  name="when"
                  value="later"
                  checked={later}
                  onChange={() => setLater(true)}
                />
                Choisir une date et une heure
              </label>
              <div className="grid" hidden={!later}>
                <label>
                  Date
                  <input
                    type="date"
                    name="day"
                    defaultValue={value('day', time.day)}
                    disabled={!later}
                    required
                  />
                </label>
                <label>
                  Heure à Meknès
                  <input
                    type="time"
                    name="start"
                    defaultValue={value('start', time.start)}
                    disabled={!later}
                    required
                  />
                </label>
              </div>
            </fieldset>
            <fieldset>
              <legend>Où souhaitez-vous terminer votre promenade ?</legend>
              <label>
                <input type="radio" name="end" checked={!arrival} onChange={() => setArrival('')} />
                Retour au point de départ
              </label>
              <label>
                <input
                  type="radio"
                  name="end"
                  checked={!!arrival}
                  disabled={options.length < 2}
                  onChange={() => setArrival(Object.keys(places).find((id) => id !== departure)!)}
                />
                Choisir un autre monument
              </label>
              {arrival && (
                <label>
                  Arrivée
                  <select
                    name="arrival"
                    value={arrival}
                    onChange={(e) => setArrival(e.target.value)}
                  >
                    {options.filter((option) => option.key !== departure)}
                  </select>
                </label>
              )}
            </fieldset>
            <details>
              <summary>Étapes obligatoires (facultatif)</summary>
              <small>
                Pour inclure une visite à l’arrivée dans le temps prévu, cochez aussi ce lieu.
              </small>
              {Object.entries(places).map(([id, p]) => (
                <label key={id}>
                  <input
                    type="checkbox"
                    name="required"
                    value={id}
                    defaultChecked={draft?.getAll('required').includes(id) ?? false}
                  />
                  {p.name}
                </label>
              ))}
            </details>
          </fieldset>
          {error && <p role="alert">{error}</p>}
          {pending && <p role="status">Calcul en cours…</p>}
          <button className="primary" disabled={pending}>
            Créer mon itinéraire
            <Icon name="arrow" />
          </button>
          {pending && (
            <button
              type="button"
              onClick={() => {
                task.cancel();
                setPending(false);
              }}
            >
              Annuler le calcul
            </button>
          )}
        </div>
      </form>
      {showRoute && result && (
        <Itinerary
          {...result}
          open={open}
          places={places}
          edit={() => history.back()}
          restart={restart}
        />
      )}
    </>
  );
}
