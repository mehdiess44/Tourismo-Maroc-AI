import { useEffect, useRef, useState } from 'react';
import type { Entity, Places } from './api';
import { Picture, Credits } from './media';
import { Icon, Rosette } from './ui';

const filters = ['Tout', 'Monuments', 'Artisanat'] as const;
export type Filter = (typeof filters)[number];
type Action = () => void;
type Resource<T> = { data?: T; error: string; retry: Action };
type Open = (id: string) => void;
const faq = [
  [
    'Comment identifier un monument ?',
    'Choisissez « Identifier un monument », puis prenez une photo de la façade ou importez une image. Appuyez sur « Analyser la photo » pour lancer la recherche.',
  ],
  [
    'Quels monuments puis-je reconnaître ?',
    'Le catalogue réunit huit monuments de Meknès. La reconnaissance automatique dépend du modèle disponible et ne couvre pas forcément toutes les fiches.',
  ],
  [
    'Que faire si le résultat est incertain ?',
    'Reculez pour cadrer toute la façade et reprenez la photo à la lumière du jour. Vous pouvez aussi rechercher le monument dans le catalogue.',
  ],
  [
    'Comment personnaliser ma promenade ?',
    'Choisissez un monument de départ, la durée, vos centres d’intérêt et votre rythme. Vous pouvez préciser une date, une heure et des étapes obligatoires.',
  ],
  [
    'D’où viennent les informations historiques ?',
    'Ouvrez la rubrique « Sources et références » sur chaque fiche documentée pour consulter les publications utilisées.',
  ],
];
export function Filters({ value, change }: { value: Filter; change: (f: Filter) => void }) {
  return (
    <div className="filters" role="group" aria-label="Filtrer les découvertes">
      {filters.map((f) => (
        <button key={f} aria-pressed={value === f} onClick={() => change(f)}>
          {f}
        </button>
      ))}
    </div>
  );
}
export function Cards({ items, open }: { items: Entity[]; open: Open }) {
  return (
    <div className="collection">
      {items.map((item) => (
        <button className="heritageCard" key={item.id} onClick={() => open(item.id)}>
          <span className="cover">
            <Picture id={item.id} small decorative />
            <span className="round">
              <Icon name="arrow" />
            </span>
          </span>
          <small>{item.kind}</small>
          <strong>{item.name}</strong>
        </button>
      ))}
    </div>
  );
}
function Mark() {
  return (
    <svg
      aria-hidden="true"
      viewBox="0 0 48 48"
      width="41"
      height="41"
      fill="none"
      stroke="currentColor"
      strokeWidth="2.6"
      strokeLinejoin="round"
    >
      <path d="M4 42V13h7V7h26v6h7v29H32V31C39 23 30 16 24 14c-6 2-15 9-8 17v11H4Z M9 19v17m30-17v17" />
      <path fill="currentColor" stroke="none" d="m24 21 2 4 4 2-4 2-2 5-2-5-4-2 4-2z" />
    </svg>
  );
}
function Brand() {
  return (
    <>
      <Mark />
      Tourismo-Maroc <sup>AI</sup>
    </>
  );
}
export function Header({
  home,
  backHome,
  scan,
}: {
  home: boolean;
  backHome: Action;
  scan: Action;
}) {
  const [menu, toggle] = useState(false);
  const trigger = useRef<HTMLButtonElement>(null);
  return (
    <header
      className={home ? 'topbar floating' : 'topbar'}
      onKeyDown={(e) => {
        if (e.key === 'Escape') {
          toggle(false);
          trigger.current?.focus();
        }
      }}
    >
      <button
        className="brand"
        aria-label="Tourismo-Maroc AI · Accueil"
        onClick={() => {
          toggle(false);
          if (home) window.scrollTo(0, 0);
          else backHome();
        }}
      >
        <Brand />
      </button>
      {home ? (
        <>
          <button
            ref={trigger}
            className="menu"
            aria-expanded={menu}
            aria-controls="sections"
            onClick={() => toggle(!menu)}
          >
            Menu
          </button>
          <nav id="sections" className={menu ? 'expanded' : ''} aria-label="Sections">
            {[
              ['decouvrir', 'Explorer'],
              ['vision', 'Photo IA'],
              ['artisanat', 'Artisanat'],
              ['parcours', 'Parcours'],
            ].map(([id, label]) => (
              <a
                key={id}
                href={'#' + id}
                onClick={(e) => {
                  e.preventDefault();
                  toggle(false);
                  const section = document.getElementById(id);
                  section?.focus({ preventScroll: true });
                  section?.scrollIntoView({
                    behavior: window.matchMedia?.('(prefers-reduced-motion: reduce)').matches
                      ? 'instant'
                      : 'smooth',
                  });
                }}
              >
                {label}
              </a>
            ))}
          </nav>
          <button
            className="scan"
            onClick={() => {
              toggle(false);
              scan();
            }}
          >
            <Icon name="camera" /> Scanner
          </button>
        </>
      ) : (
        <div className="location">
          <Icon name="pin" />
          Meknès, Maroc
        </div>
      )}
    </header>
  );
}
export function Footer({ home, explore }: { home: boolean; explore: Action }) {
  return (
    <footer>
      {home && (
        <div className="farewell">
          <Mark />
          <span className="kicker">Au cœur du Maroc</span>
          <h2>
            Meknès <em>vous attend.</em>
          </h2>
          <button onClick={explore}>
            Commencer l’exploration <Icon name="arrow" />
          </button>
        </div>
      )}
      <div className="footline">
        <span className="brand">
          <Brand />
        </span>
        <Credits />
      </div>
    </footer>
  );
}
export function Home({
  catalog,
  places,
  open,
  scan,
  explore,
  plan,
}: {
  catalog: Resource<Entity[]>;
  places: Resource<Places>;
  open: Open;
  scan: Action;
  explore: (filter: Filter) => void;
  plan: Open;
}) {
  const [filter, change] = useState<Filter>('Tout');
  const [departure, choose] = useState('');
  const [paused, pause] = useState(false);
  const root = useRef<HTMLDivElement>(null);
  useEffect(() => {
    if (!window.IntersectionObserver) return;
    const observer = new IntersectionObserver((entries) =>
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add('arrived');
          observer.unobserve(entry.target);
        }
      }),
    );
    root.current?.querySelectorAll('.reveal').forEach((el) => observer.observe(el));
    return () => observer.disconnect();
  }, []);
  const items = catalog.data ?? [];
  const picks =
    filter === 'Tout'
      ? ['moulay-ismail', 'poterie', 'heri-es-souani']
      : filter === 'Artisanat'
        ? ['zellige', 'tapis', 'babouches']
        : ['dar-jamai', 'moulay-ismail', 'agdal'];
  const available = items.filter(
    (i) => filter === 'Tout' || i.kind === (filter === 'Monuments' ? 'monument' : 'artisanat'),
  );
  const selection = [
    ...new Set([
      ...picks.map((key) => available.find((i) => i.id === key)).filter((i): i is Entity => !!i),
      ...available,
    ]),
  ].slice(0, 3);
  const starts = items.filter((i) => i.kind === 'monument' && places.data?.[i.id]);
  const start = starts.find((i) => i.id === departure) ?? starts[0];
  const failed = catalog.error || places.error;
  return (
    <div ref={root} className={paused ? 'paused' : ''}>
      <div className="landscape">
        <div className="panorama">
          <picture>
            <source
              media="(max-width:46rem)"
              srcSet={new URL('./assets/media/bab-mansour-mobile.webp', import.meta.url).href}
            />
            <Picture id="bab-mansour" priority decorative />
          </picture>
        </div>
        <section className="hero">
          <span className="kicker">Meknès · Maroc</span>
          <h1 tabIndex={-1}>
            Mille histoires.
            <br />
            Une seule ville.
          </h1>
          <p>Explorez les monuments et les savoir‑faire de Meknès avec votre guide IA.</p>
          <div className="cta">
            <button onClick={scan}>
              Identifier un monument <Icon name="arrow" />
            </button>
            <button className="glass" onClick={() => explore('Tout')}>
              Explorer <Icon name="compass" />
            </button>
          </div>
          <div className="photoNote">
            <span>
              <Icon name="pin" />
              Bab Mansour
            </span>
            <button
              className="motion"
              aria-label={paused ? 'Reprendre l’animation' : 'Suspendre l’animation'}
              onClick={() => pause(!paused)}
            >
              {paused ? '▶' : 'Ⅱ'}
            </button>
          </div>
        </section>
        <section className="discover wrap" id="decouvrir" tabIndex={-1}>
          <div className="row">
            <div>
              <span className="kicker">Au fil de la médina</span>
              <h2>Que souhaitez‑vous découvrir ?</h2>
            </div>
            <Filters value={filter} change={change} />
          </div>
          {selection.length ? (
            <Cards items={selection} open={open} />
          ) : catalog.error || catalog.data ? (
            <button onClick={catalog.retry}>Recharger le catalogue</button>
          ) : (
            <p role="status">Chargement des découvertes…</p>
          )}
          <button className="seeAll" onClick={() => explore(filter)}>
            Voir tout le catalogue <Icon name="arrow" />
          </button>
        </section>
      </div>
      <section className="intro wrap reveal">
        <span className="kicker">Tourismo-Maroc AI</span>
        <h2>
          Chaque monument raconte
          <br />
          <em>une histoire.</em>
        </h2>
        <p>
          De la porte Bab Mansour aux mosaïques de Dar Jamaï, laissez les détails guider votre
          regard.
        </p>
        <div className="steps">
          {(
            [
              ['camera', 'Identifier', 'Photographiez une façade.'],
              ['gate', 'Découvrir', 'Retrouvez son histoire et ses décors.'],
              ['route', 'Planifier', 'Composez votre promenade à pied.'],
            ] as const
          ).map(([icon, title, text]) => (
            <div key={icon}>
              <Icon name={icon} />
              <h3>{title}</h3>
              <p>{text}</p>
            </div>
          ))}
        </div>
      </section>
      <section className="split vision wrap reveal" id="vision" tabIndex={-1}>
        <div className="editorialPhoto">
          <Picture id="facade" small />
          <span>Bab Mansour</span>
        </div>
        <div className="story">
          <span className="kicker">Reconnaissance par IA</span>
          <h2>
            Une photo.
            <br />
            <em>Toute une histoire.</em>
          </h2>
          <p>
            Une porte attire votre regard ? Prenez-la en photo pour retrouver sa fiche et les
            détails à observer sur place.
          </p>
          <button className="primary" onClick={scan}>
            Essayer la reconnaissance <Icon name="camera" />
          </button>
        </div>
      </section>
      <section className="split craft wrap reveal" id="artisanat" tabIndex={-1}>
        <div className="story">
          <span className="kicker">Artisanat marocain</span>
          <h2>
            Des mains expertes.
            <br />
            <em>Un héritage vivant.</em>
          </h2>
          <p>
            Du cuir des babouches à l’émail de la poterie, découvrez les matières et les gestes de
            quatre métiers.
          </p>
          <div className="craftLinks">
            {items
              .filter((i) => i.kind === 'artisanat')
              .map((i) => (
                <button key={i.id} onClick={() => open(i.id)}>
                  {i.name}
                  <Icon name="arrow" />
                </button>
              ))}
          </div>
          <button className="link" onClick={() => explore('Artisanat')}>
            Explorer l’artisanat <Icon name="arrow" />
          </button>
        </div>
        <div className="polaroid">
          <Picture id="babouches" small />
          <em>Les couleurs du cuir</em>
          <small>Babouches · Marrakech</small>
        </div>
      </section>
      <div className="sage">
        <section className="split wrap reveal" id="parcours" tabIndex={-1}>
          <div className="story">
            <span className="kicker">Votre promenade à pied</span>
            <h2>
              Meknès,
              <br />
              <em>à votre rythme.</em>
            </h2>
            <p>
              Choisissez votre point de départ et le temps dont vous disposez. Votre parcours se
              dessine selon vos envies.
            </p>
            <Rosette />
          </div>
          <div className="planPreview">
            <label>
              Point de départ
              <select
                value={start?.id ?? ''}
                disabled={!start}
                onChange={(e) => choose(e.target.value)}
              >
                {starts.map((i) => (
                  <option key={i.id} value={i.id}>
                    {i.name}
                  </option>
                ))}
              </select>
            </label>
            {start ? (
              <>
                <div className="originPhoto">
                  <Picture id={start.id} small decorative />
                </div>
                <button className="primary" onClick={() => plan(start.id)}>
                  Personnaliser ma promenade <Icon name="arrow" />
                </button>
              </>
            ) : failed || (catalog.data && places.data) ? (
              <>
                <p>{failed || 'Aucun départ disponible.'}</p>
                <button
                  onClick={() => {
                    catalog.retry();
                    places.retry();
                  }}
                >
                  Recharger les départs
                </button>
              </>
            ) : (
              <p role="status">Chargement des départs…</p>
            )}
          </div>
        </section>
      </div>
      <section className="split wrap faq reveal">
        <div>
          <span className="kicker">Questions fréquentes</span>
          <h2>
            Avant de <em>partir.</em>
          </h2>
        </div>
        <div>
          {faq.map(([q, a]) => (
            <details key={q}>
              <summary>{q}</summary>
              <p>{a}</p>
            </details>
          ))}
        </div>
      </section>
    </div>
  );
}
