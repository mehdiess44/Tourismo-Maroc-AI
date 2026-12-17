import { Cards, Filters, type Filter } from './Home';
import { Picture } from './media';
import { useEffect, useState } from 'react';
import { api, type Entity, type Places } from './api';
import { focusTitle, Icon, Visual } from './ui';

export function useResource<P extends '/catalog' | '/places' | `/entities/${string}`>(path: P) {
  type Data = Awaited<ReturnType<typeof api<P>>>;
  const [data, setData] = useState<Data>();
  const [error, setError] = useState('');
  const [revision, setRevision] = useState(0);
  useEffect(() => {
    const controller = new AbortController();
    setError('');
    setData(undefined);
    api(path, controller.signal)
      .then((value) => {
        if (!controller.signal.aborted) setData(value as Data);
      })
      .catch((e) => {
        if (!controller.signal.aborted) setError(e.message);
      });
    return () => controller.abort();
  }, [path, revision]);
  return { data, error, retry: () => setRevision((n) => n + 1) };
}
type Catalog = ReturnType<typeof useResource<'/catalog'>>;
type PlacesResult = ReturnType<typeof useResource<'/places'>>;
const fold = (s: string) =>
  s
    .normalize('NFD')
    .replace(/\p{Diacritic}/gu, '')
    .toLowerCase();
export function Explorer({
  filter,
  setFilter,
  catalog,
  query,
  search,
  open,
}: {
  filter: Filter;
  setFilter: (filter: Filter) => void;
  catalog: Catalog;
  query: string;
  search: (s: string) => void;
  open: (id: string) => void;
}) {
  const { data, error, retry } = catalog;
  const results = data?.filter(
    (item) =>
      (filter === 'Tout' || item.kind === (filter === 'Monuments' ? 'monument' : 'artisanat')) &&
      [item.name, ...item.aliases].some((name) => fold(name).includes(fold(query.trim()))),
  );
  return (
    <section className="sheet">
      <div className="banner">
        <Picture id="heri-es-souani" decorative priority />
        <div className="eyebrow">Meknès</div>
        <h1 tabIndex={-1}>
          Monuments et <em>artisanat</em>
        </h1>
      </div>
      <label>
        Rechercher dans le catalogue
        <input
          type="search"
          placeholder="Nom ou autre appellation"
          value={query}
          onChange={(e) => search(e.target.value)}
        />
      </label>
      <Filters value={filter} change={setFilter} />
      {error ? (
        <p role="alert">{error}</p>
      ) : !data ? (
        <p role="status">Chargement du catalogue…</p>
      ) : !results?.length ? (
        <p role="status">Aucune fiche trouvée.</p>
      ) : null}
      {(error || data?.length === 0) && <button onClick={retry}>Recharger le catalogue</button>}
      <Cards items={results ?? []} open={open} />
    </section>
  );
}
function source(url: string) {
  return /^https?:\/\//i.test(url);
}
export function Monument({
  id,
  photo,
  catalog,
  places,
  open,
  plan,
}: {
  id: string;
  photo?: string;
  catalog: Catalog;
  places: PlacesResult;
  open: (id: string) => void;
  plan?: () => void;
}) {
  const { data: item, error, retry } = useResource(`/entities/${encodeURIComponent(id)}`);
  useEffect(() => {
    if (item) focusTitle();
  }, [item]);
  if (error || (item && (item.id !== id || (photo && item.kind !== 'monument'))))
    return (
      <section className="sheet">
        <p role="alert">{error || 'Fiche incompatible.'}</p>
        <button onClick={retry}>Réessayer la fiche</button>
      </section>
    );
  if (!item) return <p role="status">Chargement de la fiche…</p>;
  const monument = item.kind === 'monument';
  const place: Places[string] | undefined = places.data?.[id];
  const minutes = item.visit_minutes ?? place?.minutes;
  const related = new Set([
    ...item.related,
    ...(catalog.data ?? []).filter((other) => other.related.includes(id)).map((other) => other.id),
  ]);
  const names = (key: string) => catalog.data?.find((other) => other.id === key)?.name ?? key;
  const crafts =
    item.crafts?.filter(
      (c) => source(c.source) && ['decor', 'objet', 'atelier'].includes(c.type),
    ) ?? [];
  const hours = item.published_hours;
  return (
    <section className="spread detail">
      <Visual id={id} photo={photo} />
      <article className="copy">
        <div className="eyebrow">{monument ? 'Monument' : 'Artisanat'}</div>
        <h1 tabIndex={-1}>{item.name}</h1>
        <div className="location">
          <Icon name="pin" />
          Meknès{minutes != null && ` · Visite de ${minutes} min`}
        </div>
        {item.summary && <p>{item.summary}</p>}
        {item.history && (
          <>
            <h2>Histoire</h2>
            <p>{item.history}</p>
          </>
        )}
        {item.architecture && (
          <>
            <h2>Architecture</h2>
            <p>{item.architecture}</p>
          </>
        )}
        {item.facts.length > 0 ? (
          <>
            <h2>Repères et détails à observer</h2>
            <ol className="facts">
              {item.facts.map((fact, i) => (
                <li key={i}>{fact.text}</li>
              ))}
            </ol>
            <details>
              <summary>Sources et références</summary>
              {item.facts.map((fact, i) => (
                <div key={i}>
                  {source(fact.url) && (
                    <a target="_blank" rel="noreferrer" href={fact.url}>
                      {i + 1}. {fact.passage || 'Consulter la source'}
                    </a>
                  )}
                  {fact.checked_on && <small>Consultée le {fact.checked_on}</small>}
                </div>
              ))}
            </details>
          </>
        ) : (
          !item.summary && !item.history && <p>Fiche en cours de documentation.</p>
        )}
        {hours ? (
          <p>
            Horaires publiés · {hours.text}{' '}
            {source(hours.url) && (
              <a href={hours.url} target="_blank" rel="noreferrer">
                Source du {hours.checked_on}
              </a>
            )}
          </p>
        ) : (
          monument && <p>Horaires inconnus. Vérifiez l’accès avant de partir.</p>
        )}
        <h2>{monument ? 'Artisanat associé' : 'Lieux associés'}</h2>
        {crafts.map((c) => (
          <p key={c.id + c.type}>
            {names(c.id)} · {{ decor: 'Décor', objet: 'Objet', atelier: 'Atelier' }[c.type]}{' '}
            <a href={c.source} target="_blank" rel="noreferrer">
              Source
            </a>
          </p>
        ))}
        {monument && !crafts.length && <small>Présence sur place non documentée</small>}
        {!monument && (
          <small>
            Une photo seule ne permet pas de vérifier l’origine ou l’authenticité de l’objet.
          </small>
        )}
        {[...related].map((key) => (
          <button className="link related" key={key} onClick={() => open(key)}>
            <Picture id={key} small decorative />
            {names(key)}
            <Icon name="arrow" />
          </button>
        ))}
        {monument && plan && (
          <div className="actions">
            {places.error || (places.data && !place) ? (
              <>
                <p role="alert">Lieu indisponible pour la promenade.</p>
                <button onClick={places.retry}>Recharger les lieux</button>
              </>
            ) : (
              <button className="primary" disabled={!place} onClick={plan}>
                {place ? 'Préparer ma promenade' : 'Chargement des lieux…'}
                <Icon name="arrow" />
              </button>
            )}
          </div>
        )}
      </article>
    </section>
  );
}
