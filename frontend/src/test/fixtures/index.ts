import type { Entity, Places, Route } from '../../api';
export const candidate = {
  status: 'candidate',
  model_version: 'sha256:example',
  candidates: [{ id: 'bab-mansour', rank: 1, score: 0.87 }],
};
export const multiple = {
  ...candidate,
  candidates: [...candidate.candidates, { id: 'dar-jamai', rank: 2, score: 0.83 }],
};
export const uncertain = { ...candidate, status: 'uncertain', candidates: [] };
export const unavailable = { status: 'unavailable', model_version: null, candidates: [] };
export const invalidImage = { detail: 'Image illisible.' };
export const networkError = new TypeError('offline');
export const partial: Entity = {
  id: 'bab-mansour',
  name: 'Bab Mansour',
  aliases: ['Bab El Mansour'],
  related: [],
  kind: 'monument',
  facts: [],
};
export const full: Entity = {
  ...partial,
  id: 'dar-jamai',
  name: 'Dar Jamaï',
  aliases: [],
  visit_minutes: 25,
  summary: 'Palais de Meknès',
  history: 'Repère historique de test',
  architecture: 'Décor de test',
  crafts: [{ id: 'zellige', type: 'decor', source: 'https://example.org/decor' }],
};
export const craft: Entity = {
  ...partial,
  id: 'zellige',
  name: 'Zellige',
  kind: 'artisanat',
  aliases: ['Zellij'],
  related: ['dar-jamai'],
  facts: [
    {
      text: 'La restauration du palais Dar Jamaï a conservé le zellige.',
      url: 'https://fnm.ma/museums/37',
      passage: 'À propos du musée',
      checked_on: '2026-11-30',
    },
  ],
};
export const catalog = [partial, full, craft];
export const places: Places = {
  'bab-mansour': { name: 'Bab Mansour', position: [33.89, -5.56] },
  'dar-jamai': { name: 'Dar Jamaï', position: [33.89, -5.57] },
};
const date = '2026-12-23T';
export const short: Route = {
  status: 'ok',
  minutes: 55,
  geometry: [],
  departure_position: places['bab-mansour'].position,
  warnings: ['Ouverture inconnue pour Dar Jamaï.'],
  steps: [
    {
      id: 'dar-jamai',
      ...places['dar-jamai'],
      start: date + '10:15:00+01:00',
      end: date + '10:40:00+01:00',
      walk: 15,
      wait: 0,
      visit: 25,
    },
    {
      id: 'bab-mansour',
      ...places['bab-mansour'],
      start: date + '10:55:00+01:00',
      end: date + '10:55:00+01:00',
      walk: 15,
      wait: 0,
      visit: 0,
    },
  ],
};
export const long: Route = {
  ...short,
  minutes: 75,
  meters: 2000,
  steps: [
    { ...short.steps[0], wait: 20, start: date + '10:35:00+01:00', end: date + '11:00:00+01:00' },
    { ...short.steps[1], start: date + '11:15:00+01:00', end: date + '11:15:00+01:00' },
  ],
};
export const artisan: Route = {
  ...long,
  steps: [{ ...long.steps[0], reason: 'Découvrir le zellige.' }, long.steps[1]],
};
export const impossible = {
  status: 'infeasible',
  reason: 'Budget insuffisant.',
  steps: [],
  warnings: [],
};
export const interrupted = {
  ...impossible,
  status: 'no_solution',
  reason: 'Limite de calcul atteinte.',
};
export const emptyMap = { type: 'FeatureCollection', features: [] };
