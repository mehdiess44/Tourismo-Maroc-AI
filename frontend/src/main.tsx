import { useEffect, useState, useRef } from 'react';
import { createRoot } from 'react-dom/client';
import { Photo, type Shot } from './Photo';
import { Explorer, Monument, useResource } from './Heritage';
import TripPlanner from './TripPlanner';
import { focusTitle, Icon } from './ui';
import './style.css';
import './design.css';
import './screens.css';
import { Home, Header, Footer, type Filter } from './Home';

type Page =
  | { view: 'home' | 'photo' | 'catalog' | 'route' }
  | { view: 'detail'; id: string; recognized?: boolean }
  | { view: 'trip'; id: string };
export function App() {
  const [shot, change] = useState<Shot>();
  const [query, search] = useState('');
  const [pages, setPages] = useState<Page[]>([{ view: 'home' }]);
  const [filter, setFilter] = useState<Filter>('Tout');
  const [session] = useState(() => Math.random());

  const restartPending = useRef(false);
  const drafts = useRef(new Map<string, FormData>());
  const page = pages.at(-1)!;
  const catalog = useResource('/catalog');
  const places = useResource('/places');
  useEffect(
    () => () => {
      if (shot) URL.revokeObjectURL(shot.url);
    },
    [shot],
  );
  useEffect(() => {
    history.replaceState({ session, index: 0 }, '');
    function pop(e: PopStateEvent) {
      if (e.state?.session !== session) return;
      if (restartPending.current) {
        restartPending.current = false;
        history.pushState({ session, index: 1 }, '');
        setPages([{ view: 'home' }, { view: 'photo' }]);
      } else setPages((old) => old.slice(0, e.state.index + 1));
    }
    window.addEventListener('popstate', pop);
    return () => window.removeEventListener('popstate', pop);
  }, [session]);
  useEffect(() => {
    focusTitle();
  }, [pages]);
  function navigate(next: Page) {
    history.pushState({ session, index: pages.length }, '');
    setPages((old) => [...old, next]);
  }
  function open(id: string) {
    navigate({ view: 'detail', id });
  }
  function restart() {
    drafts.current.clear();
    change(undefined);
    search('');
    setFilter('Tout');
    restartPending.current = true;
    history.go(1 - pages.length);
  }
  const tripIndex = pages.findIndex((p) => p.view === 'route');
  return (
    <>
      <Header
        home={page.view === 'home'}
        backHome={() => history.go(1 - pages.length)}
        scan={() => navigate({ view: 'photo' })}
      />
      <main className={page.view === 'detail' ? 'entity' : page.view}>
        {page.view === 'home' && (
          <Home
            catalog={catalog}
            places={places}
            scan={() => navigate({ view: 'photo' })}
            open={open}
            explore={(kind) => {
              search('');
              setFilter(kind);
              navigate({ view: 'catalog' });
            }}
            plan={(id) => navigate({ view: 'trip', id })}
          />
        )}
        {pages.length > 1 && (
          <nav>
            <button className="link" onClick={() => history.back()}>
              <Icon name="back" />
              Retour
            </button>
            {tripIndex !== -1 && page.view === 'detail' && (
              <button onClick={() => history.go(tripIndex - pages.length + 1)}>
                Revenir au parcours
              </button>
            )}
          </nav>
        )}
        {page.view === 'photo' && (
          <Photo
            shot={shot}
            change={change}
            open={(id) => navigate({ view: 'detail', id, recognized: true })}
            explore={() => navigate({ view: 'catalog' })}
          />
        )}
        {page.view === 'catalog' && (
          <Explorer
            filter={filter}
            setFilter={setFilter}
            catalog={catalog}
            query={query}
            search={search}
            open={open}
          />
        )}
        {pages.map((entry, i) =>
          entry.view === 'detail' ? (
            <div hidden={i !== pages.length - 1} key={i}>
              <Monument
                id={entry.id}
                photo={entry.recognized ? shot?.url : undefined}
                catalog={catalog}
                places={places}
                open={open}
                plan={tripIndex === -1 ? () => navigate({ view: 'trip', id: entry.id }) : undefined}
              />
            </div>
          ) : entry.view === 'trip' && places.data ? (
            <div hidden={page.view !== 'trip' && page.view !== 'route'} key={i}>
              <TripPlanner
                drafts={drafts.current}
                showRoute={tripIndex !== -1}
                onResult={() => navigate({ view: 'route' })}
                departureId={entry.id}
                places={places.data}
                open={open}
                restart={restart}
              />
            </div>
          ) : null,
        )}
      </main>
      <Footer
        home={page.view === 'home'}
        explore={() => {
          setFilter('Tout');
          search('');
          navigate({ view: 'catalog' });
        }}
      />
    </>
  );
}
const root = document.getElementById('root');
if (root) createRoot(root).render(<App />);
