export type Point = [number, number];
export type Places = Record<string, { name: string; position: Point; minutes?: number }>;
export type Entity = {
  id: string;
  name: string;
  kind: 'monument' | 'artisanat';
  aliases: string[];
  related: string[];
  interests?: string[];
  status?: string;
  facts: { text: string; url: string; passage: string; checked_on?: string }[];
  published_hours?: { text: string; url: string; checked_on: string };
  summary?: string;
  history?: string;
  architecture?: string;
  visit_minutes?: number;
  crafts?: { id: string; type: 'decor' | 'objet' | 'atelier'; source: string }[];
};
type Recognition = {
  status: 'candidate' | 'uncertain' | 'unavailable';
  model_version: string | null;
  candidates: { id: string; score: number; rank: number }[];
};
export const interests = {
  histoire: 'Histoire',
  architecture: 'Architecture',
  artisanat: 'Artisanat',
  musees: 'Musées',
};
export type Trip = {
  departure: string;
  arrival?: string;
  hours: number;
  speed: number;
  day: string;
  start: string;
  interests: (keyof typeof interests)[];
  required: string[];
};
export type Step = {
  id: string;
  name: string;
  position?: Point;
  walk: number;
  wait: number;
  visit: number;
  start: string;
  end: string;
  reason?: string;
};
export type Route = {
  status: 'ok';
  minutes: number;
  meters?: number;
  geometry?: Point[];
  departure_position?: Point;
  steps: Step[];
  warnings: string[];
};
export type Failure = {
  status: 'infeasible' | 'no_solution' | 'invalid_solution' | 'invalid' | 'unavailable';
  reason?: string;
  warnings: string[];
};
type Responses = {
  '/health': { status: string; vision_configured: boolean; network_ready: boolean };
  '/catalog': Entity[];
  '/places': Places;
  '/map': GeoJSON.FeatureCollection;
  '/recognitions': Recognition;
  '/itineraries': Route | Failure;
  [url: `/entities/${string}`]: Entity;
};
export async function api<P extends keyof Responses>(
  path: P,
  signal: AbortSignal,
  body?: Trip | FormData,
): Promise<Responses[P]> {
  const request: RequestInit =
    body instanceof FormData
      ? { method: 'POST', body }
      : body
        ? {
            method: 'POST',
            body: JSON.stringify(body),
            headers: { 'Content-Type': 'application/json' },
          }
        : {};
  const timeout = new AbortController();
  const cancel = () => timeout.abort();
  signal.addEventListener('abort', cancel, { once: true });
  const timer = setTimeout(cancel, 30000);
  try {
    const response = await fetch(path, { ...request, signal: timeout.signal });
    if (!response.ok) {
      if (response.status === 411) throw Error('La taille de la photo est requise. Réessayez avec un autre fichier.');
      if (response.status === 413) throw Error('La photo dépasse 5 Mio.');
      if (response.status === 422 && path === '/recognitions') {
        const value: { detail?: unknown } = await response.json().catch(() => ({}));
        if (typeof value.detail === 'string' && value.detail.includes('5 Mio'))
          throw Error('La photo dépasse 5 Mio.');
      }
      if (response.status === 422)
        throw Error(
          path === '/recognitions'
            ? 'Image invalide. Choisissez un JPEG, PNG ou WebP de 16 mégapixels maximum.'
            : 'Vérifiez les lieux, la date et l’heure de départ.',
        );
      if (response.status === 404) throw Error('Fiche introuvable.');
      throw Error('Service momentanément indisponible. Réessayez.');
    }
    return await response.json();
  } catch (error) {
    if (error instanceof TypeError || error instanceof SyntaxError || timeout.signal.aborted)
      throw Error('Connexion au service impossible. Réessayez.');
    throw error;
  } finally {
    clearTimeout(timer);
    signal.removeEventListener('abort', cancel);
  }
}
export function recognizedId(result: Recognition) {
  const [candidate] = result.candidates;
  return result.status === 'candidate' &&
    result.candidates.length === 1 &&
    candidate?.rank === 1 &&
    Number.isFinite(candidate.score) &&
    candidate.id?.trim()
    ? candidate.id
    : null;
}
